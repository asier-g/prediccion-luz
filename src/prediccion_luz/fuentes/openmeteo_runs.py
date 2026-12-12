"""Una ejecución fija de Open-Meteo Single Runs por día de previsión.

La hora de inicialización no demuestra disponibilidad. En producción exigimos
una captura previa al corte. Las reconstrucciones históricas quedan separadas.
"""

from datetime import UTC, date, datetime, time, timedelta
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import pandas as pd

from prediccion_luz.fuentes.openmeteo import PROVEEDOR, PUNTOS, VARIABLES, es_numero

MADRID = ZoneInfo("Europe/Madrid")
MODELO = "ecmwf_ifs"
URL = "https://single-runs-api.open-meteo.com/v1/forecast"


def url_ejecucion(punto: str, dia: date) -> str:
    """Ocho días UTC cubren hasta el último intervalo de D+7 en Madrid."""
    lat, lon = PUNTOS[punto]
    parametros = {
        "latitude": f"{lat:.2f}",
        "longitude": f"{lon:.2f}",
        "models": MODELO,
        "run": f"{dia.isoformat()}T00:00",
        "hourly": ",".join(VARIABLES),
        "forecast_days": 8,
    }
    return f"{URL}?{urlencode(parametros, safe=',:')}"


def leer_ejecucion(
    sobre: dict, punto: str, dia: date, *, historico: bool = False
) -> pd.DataFrame:
    """Extrae D+2 a D+7, con una fila por hora real y variable.

    El modo histórico permite descargas posteriores sin atribuirles una
    disponibilidad observada. El día D siempre se interpreta en Madrid.
    """
    if sobre["url"] != url_ejecucion(punto, dia):
        raise ValueError(
            "Punto, modelo, ejecución o parámetros distintos de los pedidos"
        )
    inicio = datetime.combine(dia, time(0), UTC)
    corte = datetime.combine(dia, time(15), MADRID).astimezone(UTC)
    captura = datetime.fromisoformat(sobre["descargado_utc"])
    if captura.utcoffset() != timedelta(0) or captura < inicio:
        raise ValueError("Captura sin hora UTC válida o anterior a la ejecución")
    if not historico and captura > corte:
        raise ValueError("Captura posterior al corte de las 15:00 de Madrid")

    respuesta = sobre["respuesta"]
    horas = respuesta["hourly"]
    eje = pd.date_range(inicio, periods=8 * 24, freq="h")
    if respuesta.get("utc_offset_seconds") != 0 or horas["time"] != list(
        eje.strftime("%Y-%m-%dT%H:%M")
    ):
        raise ValueError("Se esperaba la ejecución completa desde las 00:00 UTC")

    objetivos = pd.date_range(
        dia + timedelta(days=2),
        dia + timedelta(days=8),
        tz=MADRID,
        freq="h",
        inclusive="left",
    ).tz_convert(UTC)
    partes = []
    for variable, unidad in VARIABLES.items():
        valores = horas.get(variable)
        if respuesta["hourly_units"].get(variable) != unidad:
            raise ValueError(f"{variable}: unidad incorrecta")
        if not isinstance(valores, list) or len(valores) != len(eje):
            raise ValueError(f"{variable}: longitud incorrecta")
        # La radiación etiquetada a las T+1 promedia el intervalo [T, T+1).
        etiquetas = objetivos
        if variable == "shortwave_radiation":
            etiquetas = objetivos + pd.Timedelta(hours=1)
        seleccion = pd.Series(valores, index=eje, dtype=object).loc[etiquetas].tolist()
        if not all(es_numero(v) for v in seleccion):
            raise ValueError(f"{variable}: faltan valores válidos entre D+2 y D+7")
        partes.append(
            pd.DataFrame(
                {"prevista_utc": objetivos, "variable": variable, "valor": seleccion}
            )
        )
    tabla = pd.concat(partes, ignore_index=True)
    tabla["proveedor"] = PROVEEDOR
    tabla["modelo"] = MODELO
    tabla["punto"] = punto
    tabla["inicializacion_utc"] = inicio
    tabla["descargado_utc"] = captura
    tabla["historico"] = historico
    tabla["disponible_utc"] = tabla["descargado_utc"].mask(tabla["historico"])
    return tabla
