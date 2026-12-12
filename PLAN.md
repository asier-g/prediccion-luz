# Plan de trabajo

Pasos para llevar el baseline a producción. El porqué de cada paso está en `CONTEXTO-PROYECTO.md`; el cómo, en `ARQUITECTURA.md`.

## Cómo usar este plan
- Las tareas van en orden dentro de cada fase. Cada tarea cabe en una sesión de trabajo y acaba en un PR.
- Al terminar una tarea, márcala con `[x]`, la fecha y el enlace al PR, **en el mismo PR**.
- Si una tarea resulta mayor de lo previsto, divídela aquí antes de seguir.
- Las tareas marcadas con 👤 necesitan al autor (cuentas, tokens, decisiones). El agente no puede hacerlas solo.
- "Aceptado" significa que se cumple el criterio escrito en la tarea. Sin criterio cumplido, la tarea no está hecha.

**Por qué este orden:** lo único verdaderamente fuera de muestra son las previsiones que se emiten desde hoy en adelante, y el error real publicado solo se acumula desde que hay producción. Por eso la producción mínima (fase 3) va antes de las mejoras del modelo (fase 4), y los archivos que no se pueden recuperar después (EpexPredictor) empiezan en la fase 1.

## Fase 0. Preparación
- [x] Repositorio, baseline, `CONTEXTO-PROYECTO.md` y `CLAUDE.md` (2026-10-11).
- [x] `README.md`, `PLAN.md` y `ARQUITECTURA.md` (2026-10-12).
- [x] Licencia (2026-10-12): el repo principal queda **sin licencia** (todos los derechos reservados) para no cerrar una comercialización futura. Las integraciones de la fase 6 irán en repos aparte con MIT.
- [x] 👤 Configurar el entorno en la nube de Claude Code: red **Custom** con `www.omie.es`, `*.open-meteo.com` y `epexpredictor.batzill.com`, más la lista por defecto. Para la 1.6, añadir `api.esios.ree.es` y `web-api.tp.entsoe.eu`.
- [x] 👤 Revisar la tabla "Condiciones de uso de las fuentes" de `ARQUITECTURA.md` y marcar como verificadas las filas cuya cita sea correcta. Hechas el 2026-10-12: OMIE, Open-Meteo, ECMWF y MIBGAS. ESIOS se completa en su propia tarea.
- [x] 👤 Pedir el token personal de ESIOS con el formulario de su web y guardarlo fuera del repo (2026-10-12).
- [ ] 👤 ESIOS: por correo a la dirección de contacto de su web, preguntar si se pueden usar sus datos en un servicio de pago. Leer su aviso legal en el navegador y completar su fila.
- [x] 👤 Registrarse en la plataforma de transparencia de ENTSO-E y pedir el token de su API (lo necesita la 1.6). Guardarlo como secreto.
- [ ] 👤 **Antes de la fase 8:** pedir a OMIE confirmación por escrito de que su aviso legal permite el uso comercial (el texto dice "uso libre" sin excluirlo).

## Fase 1. Canal de datos y archivos
- [x] **1.1 Esqueleto del paquete.** (2026-10-12, PR pendiente de enlazar) `pyproject.toml`, paquete en `src/prediccion_luz/`, `pytest` y `ruff`. Workflow de GitHub Actions que pasa las pruebas en cada PR.
  Aceptado: `pytest` pasa en local y en Actions.
- [ ] **1.2 Archivo diario de EpexPredictor.** Workflow diario que guarda su previsión para España **a la hora de nuestro corte** (D a las 15:00, Madrid), para que la comparación de la 3.4 sea justa. Se guarda **cifrada** con un commit en la rama `archivo` (decisión de `ARQUITECTURA.md`): el archivo es privado aunque el repo sea público. El commit diario quizá mantenga el repo activo (GitHub desactiva los workflows programados tras 60 días sin actividad), pero no está confirmado que cuenten los commits fuera de `main`.
  **En seguimiento (2026-12-12).** Hubo 26 capturas seguidas del 13 de octubre al 7 de noviembre. Del 8 de noviembre al 11 de diciembre solo se guardó la del 3 de diciembre. Los tres intentos llegaban fuera de horario. Tras cambiar a intentos cada hora y añadir el control diario, verificar de nuevo 7 días seguidos en `archivo` antes de cerrar la tarea.
  Aceptado: el workflow guarda un fichero por día sin intervención durante una semana.
- [x] **1.3 OMIE.** (2026-10-16, PR pendiente de enlazar) Descarga incremental (solo los días que faltan, 4 hilos como máximo) y lectura de `marginalpdbc` a una tabla con resolución nativa (24, 23, 25, 96, 92 o 100 periodos) y otra horaria. Guardado en Parquet. **Decidir y anotar en `ARQUITECTURA.md`** cómo se representan los días de 23 y 25 horas en las variables y en las decisiones 1 y 2 (el baseline descarta los de 23 y desalinea los de 25).
  Aceptado: pruebas con ficheros de ejemplo pequeños para cada número de periodos, incluidos los cambios de hora antes y después del 1-10-2025. Los precios horarios coinciden con los del baseline en los días sin cambio de hora.
- [x] **1.4 Open-Meteo Previous Runs.** (2026-12-12, [PR #9](https://github.com/asier-g/prediccion-luz/pull/9)) Descarga incremental de los puntos actuales a la tabla `meteo_prevista` (clave: proveedor, modelo, punto, variable, días previos, hora prevista), en Parquet. La descarga del histórico se reparte en varios días si hace falta: una petición con más de 10 variables o más de 2 semanas cuenta como varias llamadas, y el límite gratuito es de 10.000 al día.
  Aceptado: pruebas de lectura y de que una segunda ejecución no vuelve a descargar lo que ya hay.
- [x] **1.5 Hora de emisión y API de producción.** (2026-12-12, [PR #10](https://github.com/asier-g/prediccion-luz/pull/10)) `previous_day2` puede mezclar ejecuciones posteriores al corte. Reservar Previous Runs para reproducir el experimento. Usar Single Runs con ECMWF IFS de las 00 UTC de D para evaluar y producir. Fuentes, comprobación y límites en [ARQUITECTURA.md](ARQUITECTURA.md#open-meteo--single-runs-tarea-15).
  Aceptado: el lector rechaza en modo producción capturas posteriores a las 15:00 de Madrid y distingue las reconstrucciones históricas.
- [ ] **1.5b Archivo de Single Runs.** Automatizar primero la captura antes del corte. Descargar el histórico incrementalmente con presupuesto compartido con la 1.4, conservar los sobres y generar un Parquet separado. Verificar los huecos por fecha, punto y variable, incluidos los cambios de hora.
  Aceptado: una segunda ejecución reutiliza los ficheros, se documenta la cobertura desde el 14-03-2024 y hay siete días de capturas a tiempo en los siete puntos. La observación de esos siete días puede solaparse con la 1.6.
- [ ] **1.6 Previsiones de la red: comprobar y, si hace falta, archivar.** Para ESIOS y ENTSO-E (demanda, eólica y solar), comprobar:
  - qué horizontes publican: muchas previsiones son solo a D+1 y no existen el día D para D+2 a D+7. La previsión semanal de demanda de ENTSO-E es la candidata más clara;
  - si su histórico conserva lo que se sabía cada día o solo la última versión. Si solo la última, ese histórico tiene fuga y no sirve para entrenar: **poner en marcha su archivo diario** en la rama `archivo` en esta misma tarea;
  - sus condiciones de uso, también comerciales (fila en la tabla de `ARQUITECTURA.md`).

  Necesita los tokens de la fase 0. Aceptado: conclusión documentada en `ARQUITECTURA.md` y, si hace falta, el archivo diario funcionando una semana sin intervención.

## Fase 2. Evaluación como código
- [ ] **2.1 Reproducción del baseline para diagnóstico.** Reglas simples, gradient boosting con y sin meteorología, y MLP. Aislar el efecto de la zona horaria, las correcciones de OMIE y el cambio de fuente. Las cifras reproducidas con Previous Runs quedan fuera de la selección del modelo.
  Aceptado: el MAE total de cada método queda a ±0,3 €/MWh del de `baseline/resultado.txt`. Si no, explicar la diferencia.
- [ ] **2.2 Suite de evaluación fija.** Periodo de prueba, reentreno mensual con ventana creciente **agrupado por fecha de emisión D** (el baseline agrupa por fecha prevista T, lo que deja ver hasta 6 días de precios futuros al entrenar), MAE total y por horizonte, decisiones 1 y 2, e IC 95 % por bootstrap **por bloques** de días. Un comando la ejecuta y guarda el resultado en `informes/`.
  Aceptado: comparar contra las reglas sobre las mismas filas con Single Runs, publicar la cobertura y explicar las diferencias con la 2.1. Distinguir las reconstrucciones históricas de las capturas verificadas. Exigir las pruebas de la 2.3 antes de seleccionar.
- [ ] **2.3 Prueba contra fugas.** Comprobar automáticamente dos cosas: que ninguna variable usa información posterior al corte del día D, y que **ningún modelo que prevé desde D se ha entrenado con objetivos posteriores a D+1**.
  Aceptado: la prueba falla si se introduce a propósito una variable con fuga, y también si se agrupa el reentreno por fecha prevista.

## Fase 3. Producción mínima
Seleccionar en la fase 2 entre las reglas y los modelos validados. Si se publica una mediana, entrenar para ese objetivo. Desde aquí, cada previsión archivada es una prueba real fuera de muestra.
- [ ] **3.1 Previsión diaria en GitHub Actions.** Capturar OMIE D+1 y la meteorología antes del corte, con reintentos hasta las 15:00. Publicar después con los datos archivados. Guardar en la rama `archivo` la previsión, la hora real de publicación, las versiones del modelo y de los datos utilizados.
  Aceptado: una semana de previsiones archivadas sin intervención. Separar captura y publicación. Aunque el proceso arranque tarde, solo puede usar lo disponible a las 15:00, incluido OMIE. Si faltan entradas, registrar el fallo, marcar la previsión anterior como caducada y avisar (3.6).
- [ ] **3.2 JSON público** en GitHub Pages, con el esquema versionado de `ARQUITECTURA.md` (`p10` y `p90` a `null` hasta la fase 5).
- [ ] **3.3 Error real acumulado.** Cada día, comparar las previsiones archivadas con el precio real publicado por OMIE y guardar el MAE por horizonte.
  Aceptado: tabla en `informes/` y en el JSON, actualizada sola.
- [ ] **3.4 Comparación con EpexPredictor.** Nuestras previsiones publicadas frente a las suyas archivadas a la misma hora (1.2), las dos emitidas en tiempo real. MAE de D+2 a D+7 (su API sirve unos 7 días) sobre las mismas horas, con IC por bloques en cuanto haya semanas suficientes. La comparación es **privada**, como el archivo: su tabla se guarda cifrada en la rama `archivo` o solo en local, no en `informes/`.
  Aceptado: tabla cifrada, actualizada sola. Antes de medir, fijar el desfase máximo admitido respecto al corte. Desglosar las capturas tardías y dar el número de días y horas comparables por horizonte. Una captura a las 17:59 puede incorporar información adicional.
- [ ] **3.5 Modelos en sombra.** Poder ejecutar cada día uno o varios modelos candidatos junto al de producción, archivando sus previsiones sin publicarlas.
  Aceptado: un candidato de prueba archivado durante una semana junto al de producción.
- [ ] **3.6 Avisos de fallo.** Si la previsión de un día falla, se abre un *issue* automáticamente.

## Fase 4. Mejoras del modelo
**Cómo se acepta una mejora.** El año fijo de la suite sirve para **seleccionar**; las previsiones en sombra (3.5) sirven para **confirmar**. Usar el mismo año para aceptar muchos experimentos sobreajusta a ese año, aunque cada uno tenga su IC.
1. **Selección:** la mejora baja el MAE con el IC 95 % por debajo de cero frente al mejor modelo actual, sobre las mismas filas del año fijo.
2. **Confirmación:** pasa a sombra durante al menos 8 semanas y se publica si **la media de la diferencia de error (candidato − producción) es menor que cero y el extremo superior de su IC 95 % queda por debajo de +δ**.
3. **"No empeora"**, donde se use, significa solo lo segundo: extremo superior del IC 95 % de la diferencia por debajo de +δ. "El IC incluye el cero" no vale: con 8 semanas lo pasa casi cualquier modelo.
4. **δ = 1 €/MWh** (unos 4–5 % del MAE actual), provisional. Se recalcula, junto con las semanas de sombra, con la variabilidad real que mida la 2.2: si δ es muy pequeño, ningún modelo lo pasará; si es grande, no protege de nada. Decisión abierta en `ARQUITECTURA.md`.
5. **Excepciones**, que cada tarea indica:
   - mejoras que afectan a pocos días (festivos, cambios de hora): el criterio principal se aplica a los días afectados y se informa también del impacto global;
   - cambios de proveedor por motivos de licencia o de fugas (ECMWF): basta con que **no empeore**;
   - previsión probabilística: tiene su propio criterio de cobertura (4.6);
   - fuentes archivadas desde hoy (1.6), que no existen en el año fijo: se evalúan con reentreno mensual dentro del periodo archivado, contra el modelo de producción y las reglas sobre las mismas filas, y después en sombra. Necesitan archivo suficiente para entrenar y evaluar: **probablemente 6–12 meses**.

Si una mejora no se acepta, se anota igualmente en `informes/` y se descarta.

- [ ] **4.1 Previsiones de demanda, eólica y solar.** Experimento con las fuentes que la 1.6 haya dado por válidas. Si su histórico no sirve y se están archivando, se aplica la excepción de fuentes archivadas: no se podrá evaluar hasta tener meses de archivo.
- [ ] **4.2 Festivos completos:** Semana Santa, festivos autonómicos ponderados por población y puentes. Evaluar sobre los días afectados y comprobar también el efecto global. Si la prueba en sombra no contiene suficientes festivos, ampliar la observación.
- [ ] **4.3 Hidráulica.** Reservas hidroeléctricas: pesan mucho en el precio español. Antes: encontrar la fuente (Red Eléctrica o el boletín hidrológico semanal del Ministerio), su retraso de publicación y sus condiciones de uso.
- [ ] **4.4 ECMWF y más puntos meteorológicos.** Ingesta de los datos abiertos del ECMWF desde AWS (solo los campos necesarios, usando los `.index`; histórico útil desde mediados de 2024) y comparación con Open-Meteo en la suite, con más puntos o una rejilla resumida por región. Ojo:
  - los pasos son de 3 h hasta las 144 h y de 6 h después, así que D+7 hay que interpolarlo;
  - la radiación viene acumulada desde el inicio de la ejecución: hay que restar pasos;
  - con Open-Meteo, una rejilla de muchos puntos puede superar el límite de 10.000 llamadas al día.

  Aceptado: tabla en `informes/` con Open-Meteo frente a ECMWF sobre las mismas filas. Si el ECMWF no empeora, pasar a él: permite uso comercial y su hora de emisión es exacta.
- [ ] **4.5 Precio del gas** (MIBGAS o TTF). Antes: encontrar una fuente gratuita con histórico y condiciones de uso claras.
- [ ] **4.6 Previsión probabilística.** Cuantiles 10, 50 y 90. Medir la cobertura y la pérdida *pinball* **por horizonte**: una cobertura global correcta puede ocultar un 90 % en D+2 y un 70 % en D+7.
  Aceptado: cobertura del intervalo 10–90 entre el 75 % y el 85 % **en cada horizonte**, sin cuantiles cruzados. Comparar la anchura y la pérdida *pinball* con una referencia sencilla basada en errores pasados por horizonte para detectar intervalos poco informativos.
- [ ] **4.7 Deep learning.** N-HiTS o TFT con PyTorch, con salida multihorizonte. Comparado en la suite contra el mejor modelo tabular. Para experimentar se puede usar GPU gratuita (Kaggle o Colab), pero el modelo elegido debe reentrenarse en CPU en un tiempo razonable (principio 6 de `ARQUITECTURA.md`).

## Fase 5. Producción completa
- [ ] **5.1 Cuantiles en el JSON** cuando se acepte la 4.6.
- [ ] **5.2 Web** con la previsión, su incertidumbre, el error real acumulado y la atribución a Open-Meteo y OMIE.
- [ ] **5.3 Reentreno mensual automático.** La suite evalúa el procedimiento, no un modelo concreto, así que no sirve para aprobar un reentreno. Lo que hay que vigilar es el mes nuevo, lo único que el modelo actual no ha visto. El control es:
  1. **comprobar los datos del mes nuevo** antes de entrenar: días completos, precios dentro de rango, meteorología sin huecos y cambios de hora bien tratados;
  2. reentrenar con todo;
  3. **comparar las previsiones del modelo nuevo y del actual** para los próximos días: si se separan más de lo habitual, no se cambia;
  4. comprobaciones básicas: sin valores vacíos y precios dentro de un rango razonable.

  Si algo falla, se mantiene el modelo actual y se abre un *issue*. La deriva lenta la detecta el error real acumulado (3.3). No se usa una sombra corta como filtro: 1–2 semanas no dan para ninguna conclusión estadística.

## Fase 6. Integraciones
- [ ] **6.1 Sensor de Home Assistant** instalable por HACS, en español, que lee el JSON público. En un repo aparte (HACS lo exige), con licencia MIT.
- [ ] **6.2 Plantilla para evcc** y PR a su repositorio. evcc ya integra EpexPredictor: la plantilla tiene que aportar lo que él no da (cuantiles y, si la 3.4 lo confirma, mejor precisión de D+4 a D+7).
- [ ] **6.3 Artículo** con el experimento y los resultados, para difundir en foros de Home Assistant, evcc y coche eléctrico.

## Fase 7. Después
- [ ] Precio final por tarifa: PVPC (55 % a plazo en 2026) e indexadas (Octopus, Som Energia).

## Fase 8. Posible comercialización (sin detallar)
- [ ] 👤 Decidir la licencia definitiva del repo principal: AGPL-3.0, MIT o seguir reservado.
- [ ] Meteorología con uso comercial: plan de pago de Open-Meteo o el ECMWF (tarea 4.4).
- [ ] API de pago fuera de GitHub Pages, cuyas condiciones no permiten usarlo como base de un negocio.
- [ ] 👤 Validar la demanda con 3–5 empresas de consumo flexible antes de construir nada.
