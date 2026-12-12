"""Corte meteorológico de las 15:00 de Madrid con respuestas sintéticas."""

from datetime import UTC, date, datetime, time, timedelta
from urllib.parse import parse_qs, urlsplit

import pandas as pd
import pytest

from prediccion_luz.fuentes import openmeteo_runs as runs


def ejemplo(dia):
    inicio = datetime.combine(dia, time(0), UTC)
    eje = pd.date_range(inicio, periods=192, freq="h")
    return {
        "url": runs.url_ejecucion("madrid", dia),
        "descargado_utc": inicio.replace(hour=12).isoformat(),
        "respuesta": {
            "utc_offset_seconds": 0,
            "hourly_units": dict(runs.VARIABLES),
            "hourly": {
                "time": list(eje.strftime("%Y-%m-%dT%H:%M")),
                "wind_speed_100m": list(range(192)),
                "temperature_2m": list(range(192)),
                "shortwave_radiation": [None, *range(1, 192)],
            },
        },
    }


@pytest.mark.parametrize(
    ("dia", "horas", "corte_utc"),
    [
        (date(2026, 3, 27), 143, 14),
        (date(2026, 10, 23), 145, 13),
        (date(2026, 12, 31), 144, 14),
    ],
)
def test_ciclo_fijo_y_corte_local(dia, horas, corte_utc):
    sobre = ejemplo(dia)
    params = parse_qs(urlsplit(sobre["url"]).query)
    assert params["run"] == [f"{dia}T00:00"]
    assert params["models"] == ["ecmwf_ifs"]
    corte = datetime.combine(dia, time(corte_utc), UTC)
    sobre["descargado_utc"] = corte.isoformat()
    tabla = runs.leer_ejecucion(sobre, "madrid", dia)
    assert len(tabla) == 3 * horas
    assert tabla["disponible_utc"].eq(corte).all()
    assert tabla["inicializacion_utc"].eq(datetime.combine(dia, time(0), UTC)).all()
    assert not tabla.duplicated(["prevista_utc", "variable"]).any()
    local = tabla["prevista_utc"].dt.tz_convert(runs.MADRID)
    assert local.min().date() == dia + timedelta(days=2)
    assert local.max().date() == dia + timedelta(days=7)
    assert (local.min().hour, local.max().hour) == (0, 23)

    sobre["descargado_utc"] = (corte + timedelta(seconds=1)).isoformat()
    with pytest.raises(ValueError, match="posterior al corte"):
        runs.leer_ejecucion(sobre, "madrid", dia)
    historico = runs.leer_ejecucion(sobre, "madrid", dia, historico=True)
    assert historico["historico"].all()
    assert historico["disponible_utc"].isna().all()
    assert str(historico["disponible_utc"].dt.tz) == "UTC"


def test_radiacion_de_la_hora_de_entrega():
    dia = date(2026, 12, 12)
    tabla = runs.leer_ejecucion(ejemplo(dia), "madrid", dia)
    primera = tabla[tabla["prevista_utc"] == pd.Timestamp("2026-12-13T23:00Z")]
    assert primera.set_index("variable")["valor"].to_dict() == {
        "temperature_2m": 47,
        "wind_speed_100m": 47,
        "shortwave_radiation": 48,
    }


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("url", "https://previous-runs-api.open-meteo.com/v1/forecast"),
        ("descargado_utc", "2026-12-12T12:00:00"),
        ("descargado_utc", "2026-12-11T22:00:00Z"),
    ],
)
def test_rechaza_procedencia_incorrecta(campo, valor):
    dia = date(2026, 12, 12)
    sobre = ejemplo(dia)
    sobre[campo] = valor
    with pytest.raises(ValueError):
        runs.leer_ejecucion(sobre, "madrid", dia)


@pytest.mark.parametrize("campo", ["time", "wind_speed_100m", "shortwave_radiation"])
def test_rechaza_huecos(campo):
    dia = date(2026, 12, 12)
    sobre = ejemplo(dia)
    sobre["respuesta"]["hourly"][campo][100] = None
    with pytest.raises(ValueError):
        runs.leer_ejecucion(sobre, "madrid", dia)
