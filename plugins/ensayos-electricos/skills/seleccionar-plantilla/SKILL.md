---
name: seleccionar-plantilla
description: Identifica cuál de las 106 plantillas Excel de ensayos y cálculos eléctricos corresponde a una tarea y muestra su ficha (normas, campos de entrada, verificaciones, reservas). Úsala cuando el usuario pregunte "qué plantilla uso", "tengo un ensayo de…", "hay planilla para…", nombre un ID (TB-01, TR-18, SP-09, PT-02…) o describa un equipo y ensayo sin indicar el libro.
---

# Seleccionar plantilla

## Rutas

- `RAIZ` = carpeta del plugin = dos niveles sobre este archivo (`skills/seleccionar-plantilla/SKILL.md` → `../..`). En Claude Code equivale a `${CLAUDE_PLUGIN_ROOT}`.
- Ejecutar Python como `python` (en Windows, `py` si `python` no existe). Dependencia: `openpyxl` (`RAIZ/requirements.txt`).
- Catálogo: `RAIZ/data/catalogo.json`. Inventario legible: `RAIZ/references/inventario.md`.

## Áreas e IDs

| Prefijo | Área | Prefijo | Área |
| --- | --- | --- | --- |
| TB-01..16 | Ensayos base de transformador | CA | Cables |
| TR-17..30 | Transformadores (vida, CC, bushings, OLTC, secos, reactores…) | MR | Máquinas rotativas |
| TM | TC/TT de medida y protección | PT | Puesta a tierra |
| PR | Pararrayos y coordinación de aislación | LT | Líneas |
| AT | Laboratorio de alta tensión | SP | Sistemas de potencia y protecciones |
| AP | Interruptores, seccionadores, tableros, baterías | IC | Instalaciones de consumo |
| ER | FV y BESS | GM | Gestión (tendencias, informe, índice de salud) |

## Procedimiento

1. Extraer de la consulta el equipo, el ensayo o cálculo, la etapa (fábrica, recepción, campo o diagnóstico) y la normativa contractual, si se indica.
2. Buscar con `python RAIZ/scripts/catalogo.py buscar "<términos>" [--area XX] --json`. Probar sinónimos si no hay resultados: «TTR» → relación; «Doble» o «tan delta» → factor de potencia; «SFRA» → FRA; «megado» → aislación; «Ducter» → resistencia de contactos.
3. Mostrar la ficha del candidato con `python RAIZ/scripts/catalogo.py mostrar <ID>`. Por defecto entrega un resumen de 10 a 70 KB, con los campos de `Datos` y los criterios únicos con su estado. Usar `--completo` solo si es imprescindible, porque supera los 100 KB en algunos libros. No leer `data/catalogo.json` entero (≈5 MB).
4. Responder con el ID y el archivo, las normas cargadas, los datos que exige y el tipo (evaluación, cálculo o informativa). Agregar siempre las **reservas** del libro y cuántos criterios están en estado VERIFICAR.
5. Si dos plantillas son razonables (por ejemplo, TB-05 o MR-01 para aislación), explicar la diferencia y preguntar. No elegir al azar.
6. Si ninguna cubre el caso, decirlo con claridad. No forzar una plantilla inadecuada. Ofrecer la skill `crear-plantilla` y revisar «Pendiente / fuera de alcance» en `RAIZ/references/estado_verificacion.md`.

## Criterio

- Ensayos de rutina de fábrica: TB-01..16 (IEC 60076). Diagnóstico en campo: TB-05/06/12/13/14/15 y TR-19..22.
- No recomendar una plantilla informativa (por ejemplo, PT-06, SP-11 o GM-03) para emitir CUMPLE / NO CUMPLE.
- SP-01 es un cálculo radial simplificado y no reemplaza un estudio en PowerFactory. Si el caso es una red mallada, decirlo.
