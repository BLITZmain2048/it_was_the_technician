---
name: auditar-plantillas
description: Audita libros Excel de ensayos (de este plugin o del usuario) en busca de errores de fórmula, funciones no compatibles, vínculos externos, valores sin recalcular y falsos NO CUMPLE por límite vacío o medición ausente, y revisa sus criterios normativos. Úsala cuando el usuario pida "audita", "revisa la planilla", "QA", "control de calidad", "¿está bien esta fórmula?" o antes de emitir un informe con una plantilla modificada.
---

# Auditar plantillas

## Rutas

`RAIZ` = dos niveles sobre este archivo. Script: `RAIZ/scripts/auditar.py`. Convenciones: `RAIZ/references/formato_libros.md`. Antecedentes de QA por encargo: `RAIZ/references/qa/`.

## Nivel 1: auditoría automática (siempre)

```
python RAIZ/scripts/auditar.py <archivo.xlsx | carpeta> --json > auditoria.json
```

Revisa errores en caché (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A, #NUM!); funciones no compatibles con Excel 2016 o LibreOffice (XLOOKUP, LET, FILTER, etc.); vínculos externos; fórmulas sin valor en caché; y los patrones de límite vacío que da NO CUMPLE y de medición ausente que no da OBSERVAR. El código de salida 1 indica hallazgos.

## Nivel 2: revisión de ingeniería (cuando lo pidan o antes de un informe)

1. **Fórmulas clave**: recalcular a mano, en Python, 2 o 3 resultados por libro con los datos de ejemplo y comparar con tolerancia 1e-6 relativa. Priorizar correcciones de temperatura, extrapolaciones, factores K y cálculos IEEE 80 o IEC 60909.
2. **Criterios**: cada límite debe tener norma, cláusula y estado. Señalar los límites sin estado, los de una edición antigua sin advertencia y los que mezclan IEC con IEEE.
3. **Lógica del veredicto**: probar un caso que cumple, uno que no cumple, el borde exacto del límite, un límite vacío y una medición vacía. Los dos últimos deben dar OBSERVAR.
4. **Prioridad conocida de revisión**: TM-03, SP-09, SP-01, PR-05 y SP-14 solo tienen el QA de Codex. PT-02 ya se contrastó de forma independiente.
5. **Hallazgos abiertos (auditoría del 24-11-2026)**: 0 errores en las 106 plantillas, pero quedan 14 avisos de medición vacía que no dan OBSERVAR, 10 en SP-14 y 4 en TR-21. Advertirlo al usar esos libros hasta que se corrijan en el proyecto fuente.

## Independencia

Si la plantilla la creó o modificó el mismo agente en esta sesión, encargar el nivel 2 a un revisor que no haya visto la construcción: en Claude Code, el agente `auditor-plantillas`; en el puente Claude-Codex, el otro agente. Un agente no debe calificar su propio trabajo.

## Informe

Entregar una tabla con libro, hallazgo, severidad (ERROR / ADVERTENCIA / NOTA), celda y corrección propuesta. No corregir fórmulas ni criterios en `RAIZ/plantillas/` sin instrucción expresa. Para corregir, regenerar con la skill `crear-plantilla` y dejar registro en las notas del proyecto.
