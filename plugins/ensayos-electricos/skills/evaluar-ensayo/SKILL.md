---
name: evaluar-ensayo
description: Llena una plantilla Excel de ensayo eléctrico con mediciones reales, la recalcula y emite el veredicto por normativa (IEC, IEEE, Chile) con borrador de informe. Úsala cuando el usuario entregue resultados de un ensayo (tabla, CSV, PDF de protocolo, fotos de planilla) y pida "evalúa", "¿cumple?", "llena la planilla", "veredicto", "informe de ensayo" o "compara contra norma".
---

# Evaluar ensayo

## Rutas

`RAIZ` = dos niveles sobre este archivo (en Claude Code, `${CLAUDE_PLUGIN_ROOT}`). Ejecutar Python como `python` (o `py` en Windows). Leer `RAIZ/references/formato_libros.md` la primera vez en la sesión.

## Regla principal: pedir antes de calcular

Un veredicto con datos incompletos es peor que no tener veredicto. Antes de llenar, confirmar con el usuario, en **una sola** pregunta agrupada, todo lo que falte entre:

- Datos de placa: potencia, tensiones, grupo de conexión, tomas, frecuencia, refrigeración, Um y BIL cuando apliquen.
- Normativa contractual (IEC, IEEE o Chile) y especificación del mandante, si fija límites distintos.
- Condiciones del ensayo: temperatura de devanados y aceite, toma, frecuencia, instrumento y altitud cuando corresponda.
- Valores de fábrica o de referencia, para los ensayos que comparan contra ellos (TR-22, AP, FRA y tendencias).

No inventar ni suponer datos de placa. Si el usuario autoriza un supuesto, registrarlo como tal en el informe.

## Flujo

1. **Plantilla**: si no está clara, aplicar la skill `seleccionar-plantilla`.
2. **Campos**: `python RAIZ/scripts/campos.py <ID> --salida <trabajo>/valores.csv`. El CSV trae hoja, celda, etiqueta, unidad y valor de ejemplo.
3. **Mapear mediciones**: extraer los datos de la fuente del usuario y llenar `valores.csv`. Convertir unidades a las de la plantilla, por ejemplo mΩ↔Ω, kV↔V o % frente a por unidad. Si una medición no existe, dejar la celda vacía; la plantilla dará OBSERVAR, nunca un NO CUMPLE falso. **Borrar todos los valores de ejemplo** que no correspondan al equipo real.
   - En tablas y matrices (por fase, toma o tiempo), la etiqueta y la unidad deducidas pueden ser imprecisas. Identificar cada celda por `Hoja,Celda` y confirmar la cabecera real con `catalogo.py mostrar` o leyendo la hoja con openpyxl.
   - El archivo de valores puede ser **parcial**, con solo las filas que cambian, en columnas `hoja,celda,etiqueta,unidad,valor_actual`. Las celdas que no aparezcan conservan el valor de ejemplo, así que deben revisarse.
4. **Llenar**: `python RAIZ/scripts/llenar.py <ID> --valores <trabajo>/valores.csv --salida <trabajo>/<ID>_<equipo>_<fecha>.xlsx --normativa "<opción>"`. Si reporta celdas rechazadas, corregir el mapeo; nunca escribir sobre fórmulas.
5. **Recalcular (obligatorio)**: `python RAIZ/scripts/recalcular.py <salida.xlsx>`. `llenar.py` guarda con openpyxl, que borra los resultados calculados; sin recalcular no hay veredicto válido y `veredicto.py` lo advierte como caché faltante. Si no hay LibreOffice (código 2), pedir al usuario que abra el libro en Excel, lo guarde y lo devuelva, y solo entonces ejecutar el paso 6. Los temporales van a `%TEMP%\ensayos-electricos` o a la variable `ENSAYOS_TEMP`.
6. **Veredicto**: `python RAIZ/scripts/veredicto.py <salida.xlsx> --md > <trabajo>/informe.md`.
7. **Revisar con criterio de ingeniería** antes de entregar:
   - Comprobar la coherencia física: relación cercana a V1/V2; resistencias de fase parecidas; pérdidas en orden de magnitud razonable para la potencia; IR que crece con el tiempo.
   - Ante un NO CUMPLE, revisar primero un error de mapeo o de unidades y la toma o temperatura usadas. Solo después tratarlo como falla del equipo.
   - Cada criterio VERIFICAR debe aparecer como tal en el informe, con la frase «límite cargado de conocimiento técnico general; confirmar con la norma oficial o la especificación».
8. **Entregar**: el libro lleno, el informe con veredicto por normativa, las filas NO CUMPLE y OBSERVAR con su causa probable y la acción recomendada (repetir la medición, ensayo complementario o consulta al fabricante), y la lista de supuestos.

## Dónde guardar

En el espacio compartido `Codex-Compartido`, guardar el trabajo en `trabajos/<proyecto>/02_trabajo/YYYY-MM-DD_slug/` y el resultado en `03_entregables/`. Fuera de ese espacio, usar una carpeta de trabajo nueva junto a los datos del usuario. Nunca modificar `RAIZ/plantillas/`.

## Errores frecuentes que evitar

- Usar la corrección de temperatura IEC (235 Cu / 225 Al) cuando el contrato es IEEE (θref 85 °C), o al revés.
- Comparar pérdidas sin corregirlas a la temperatura de referencia ni por forma de onda.
- Evaluar descargas parciales o calentamiento con límites marcados como tentativos sin advertirlo.
- Dar un CUMPLE global cuando la normativa elegida en `Datos` no es la contractual.
