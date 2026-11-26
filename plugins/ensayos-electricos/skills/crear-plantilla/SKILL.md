---
name: crear-plantilla
description: Diseña y genera una plantilla Excel nueva de ensayo o cálculo eléctrico con el mismo estándar del plugin (hojas Instrucciones, Datos, una por normativa y Resumen; veredicto CUMPLE / NO CUMPLE / OBSERVAR; estado CONTRASTADO/VERIFICAR) usando xl_lib.py y un generador Python. Úsala cuando el usuario pida "crea una planilla para…", "nueva plantilla", "agrega el ensayo X" o cuando ninguna de las 106 existentes cubra el caso.
---

# Crear plantilla

## Rutas

`RAIZ` = dos niveles sobre este archivo. Leer antes de empezar `RAIZ/references/guia_generadores.md` y `RAIZ/references/formato_libros.md`. Librería: `RAIZ/scripts/lib/xl_lib.py`. Ejemplos: `RAIZ/scripts/generadores/`.

## 1. Especificación (pedir antes de programar)

Confirmar con el usuario, en una sola ronda:

- El ensayo o cálculo, el equipo y el alcance (fábrica, recepción o campo).
- Las normativas que debe tener cada hoja (IEC, IEEE, Chile u otra) y la edición.
- Las fuentes de los criterios: si el usuario aporta la norma, el criterio queda CONTRASTADO; si no, queda VERIFICAR.
- Los datos de entrada con su unidad, las verificaciones con su fórmula y límite, y un ejemplo numérico realista para el área.

Revisar primero si una plantilla existente ya lo cubre con `python RAIZ/scripts/catalogo.py buscar ...`. Una plantilla duplicada es una mala idea: proponer una extensión en su lugar.

## 2. Construcción

1. Copiar el generador de ejemplo más parecido de `RAIZ/scripts/generadores/` a una carpeta de trabajo y asignar el siguiente ID libre del área (consultar el catálogo).
2. Programar con las funciones de `xl_lib.py`. Reglas:
   - Celdas de entrada amarillas con texto azul; parámetros de criterio celestes y editables.
   - Una fila por verificación con medido, referencia, desviación, límites, RESULTADO, criterio, cláusula y estado.
   - Límite vacío o medición vacía da OBSERVAR, nunca NO CUMPLE.
   - Solo funciones compatibles con Excel 2010 y LibreOffice: nada de XLOOKUP, LET, FILTER, LAMBDA, IFS, SWITCH, TEXTJOIN ni similares.
   - Sin vínculos externos ni macros.
3. Ejecutar con la carpeta de salida como argumento. No sobrescribir `RAIZ/plantillas/` sin el flag `--sobrescribir` y una instrucción expresa.

## 3. Verificación (obligatoria)

1. `python RAIZ/scripts/recalcular.py <nuevo.xlsx>`
2. `python RAIZ/scripts/auditar.py <nuevo.xlsx>`: 0 errores.
3. Contraste independiente de 2 o 3 resultados en Python, y las pruebas de borde, de límite vacío y de medición vacía.
4. `python RAIZ/scripts/veredicto.py <nuevo.xlsx> --md` y revisar que el texto sea coherente.
5. Si se acepta: copiar a `RAIZ/plantillas/<AREA>/`, ejecutar `python RAIZ/scripts/catalogo.py construir` y agregar la fila a `RAIZ/references/inventario.md`.

## 4. Entrega

Entregar el libro, el generador, una nota QA breve (pruebas hechas, criterios VERIFICAR y reservas) y la ruta. En el espacio compartido `Codex-Compartido`, guardar el trabajo en `02_trabajo/YYYY-MM-DD_slug/`, el resultado en `03_entregables/<AREA>/` y la nota en `04_notas/`.
