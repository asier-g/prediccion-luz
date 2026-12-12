# Previsión del precio de la luz en España a 7 días

Previsión abierta del precio horario del mercado diario de OMIE (España) de **2 a 7 días vista**, con su incertidumbre y su error real publicado.

> **Estado:** en desarrollo. Por ahora hay un experimento base; el canal de datos y la previsión diaria están en construcción (ver [PLAN.md](PLAN.md)).

## Por qué
El precio de mañana se publica hacia las 13:00. Más allá no hay nada en las herramientas que se usan en España. Quien carga un coche eléctrico, una batería o la aerotermia con una tarifa indexada no puede elegir el mejor **día** de la semana, solo la mejor hora de mañana.

## Resultados del experimento base
Resultados retrospectivos provisionales (02-10-2025 a 11-10-2026, 47.160 filas). El reentrenamiento y la meteorología del experimento pueden incluir información posterior al corte. La fase 2 repetirá la evaluación con el corte corregido. Error medio absoluto en €/MWh (precio medio en la prueba de 79 €/MWh):

| Método | Total | D+2 | D+7 |
|---|---|---|---|
| Mejor regla simple: media de 7 días a esa hora | 25,7 | 22,9 | 27,5 |
| Gradient boosting con meteorología prevista | 22,0 | 18,9 | 25,0 |
| Red neuronal (MLP) con meteorología prevista | **21,7** | **18,3** | 25,7 |

- En este experimento el ML con meteorología redujo el error un 15–16 % frente a la mejor regla. Sin meteorología perdió contra ella. Falta medir cuánto se mantiene al corregir el corte.

Detalle, decisiones prácticas y limitaciones en [baseline/README.md](baseline/README.md).

## Estructura
- [baseline/](baseline/): experimento original, reproducible.
- [PLAN.md](PLAN.md): pasos a seguir.
- [ARQUITECTURA.md](ARQUITECTURA.md): diseño del sistema y decisiones.
- [CONTEXTO-PROYECTO.md](CONTEXTO-PROYECTO.md): objetivo, datos y competencia.

## Reproducir el experimento base
```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt     # en Linux/macOS: .venv/bin/pip
.venv/Scripts/python baseline/descarga_datos.py datos   # 15–25 min
.venv/Scripts/python baseline/prevision_omie.py datos/omie datos/meteo
```

## Desarrollo
```bash
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/pip install -e . --no-deps
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m ruff format --check .
.venv/Scripts/python -m pytest
.venv/Scripts/python -m prediccion_luz.fuentes.omie datos   # precios de OMIE: baja solo lo que falta
```

## Fuentes de datos
- Precios: [OMIE](https://www.omie.es/), mercado diario.
- Meteorología prevista de [Open-Meteo](https://open-meteo.com/) y ECMWF, con atribución [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Previous Runs para el experimento original y Single Runs para la evaluación corregida.

## Licencia
Por ahora, todos los derechos reservados. Las integraciones para Home Assistant y evcc se publicarán con licencia abierta.

## Aviso
Es una previsión orientativa, no el precio oficial. El precio oficial es el que publica OMIE.
