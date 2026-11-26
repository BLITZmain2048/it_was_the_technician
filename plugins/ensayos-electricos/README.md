# ensayos-electricos — plugin para Claude Code y Codex

Pone al alcance de un agente de IA las **106 plantillas Excel** del proyecto *Plantillas de ensayos de transformadores*: 16 ensayos base de transformador más 90 libros de TR, TM, PR, AT, AP, CA, MR, PT, LT, SP, IC, ER y GM. Junto con ellas incluye scripts para usarlas sin abrir Excel, skills de flujo de trabajo y agentes especializados.

## Contenido

| Componente | Ruta | Plataforma |
| --- | --- | --- |
| Manifiesto Claude Code / Claude desktop | `.claude-plugin/plugin.json` | Claude |
| Manifiesto Codex | `.codex-plugin/plugin.json` | Codex |
| Skills (5) | `skills/` | Ambas |
| Agentes (3) | `agents/` | Claude (en Codex, ver `AGENTS.md`) |
| Scripts Python | `scripts/` | Ambas |
| Plantillas Excel (106) | `plantillas/` | Ambas |
| Catálogo de libros | `data/catalogo.json` | Ambas |
| Referencias | `references/` | Ambas |
| Pruebas | `tests/` | — |

### Skills

| Skill | Para qué |
| --- | --- |
| `seleccionar-plantilla` | Encontrar el libro adecuado y su ficha (normas, campos, reservas). |
| `evaluar-ensayo` | Llenar con mediciones reales, recalcular, emitir veredicto e informe. |
| `consulta-normativa` | Responder límites y criterios con cláusula y estado CONTRASTADO/VERIFICAR. |
| `auditar-plantillas` | QA automático y de ingeniería de libros Excel. |
| `crear-plantilla` | Generar plantillas nuevas con el mismo estándar (xl_lib + generador). |

### Agentes (Claude Code)

`ingeniero-ensayos` (evaluación de punta a punta), `experto-normativo` (solo lectura, con búsqueda web) y `auditor-plantillas` (revisor independiente).

### Scripts

```
python scripts/catalogo.py buscar "relacion transformacion"
python scripts/catalogo.py mostrar TB-01
python scripts/campos.py TB-01 --salida valores.csv
python scripts/llenar.py TB-01 --valores valores.csv --salida TB-01_T1.xlsx --normativa "IEC"
python scripts/recalcular.py TB-01_T1.xlsx          # requiere LibreOffice
python scripts/veredicto.py TB-01_T1.xlsx --md
python scripts/auditar.py plantillas/
```

Requisitos: Python 3.9 o superior, `pip install -r requirements.txt` (openpyxl) y LibreOffice (opcional, para recalcular sin Excel).

## Instalación

**Claude Code**: `/plugin marketplace add <carpeta del marketplace>` y luego `/plugin install ensayos-electricos@ensayos-marketplace`. Para probar en local también sirve `claude --plugin-dir <ruta>/ensayos-electricos`.

**Claude desktop**: abrir el archivo `ensayos-electricos.plugin` desde el chat y aceptar.

**Codex**: ejecutar `instalar_codex.ps1` (Windows), que copia el plugin a `~/.codex/plugins/` y lo registra en `~/.agents/plugins/marketplace.json`. Luego, en Codex, usar `/plugins` para activarlo. Para usar los roles de agente, copiar `AGENTS.md` al repositorio de trabajo o fusionarlo con el existente.

## Advertencias técnicas

- **Estado de los criterios**: la mayoría está en estado VERIFICAR, es decir, cargada de conocimiento técnico general y no contrastada con el texto oficial de IEC o IEEE. Leer `references/estado_verificacion.md` antes de emitir un informe.
- Las plantillas informativas o simplificadas (PT-06, SP-11, GM-03, CA-06 y SP-01) no sirven para dictaminar CUMPLE / NO CUMPLE.
- En SP-14 (10 celdas) y TR-21 (4 celdas), una medición vacía no da OBSERVAR. Revisar el resultado de esas celdas hasta que se corrija en el proyecto fuente (detalle: `python scripts/auditar.py SP-14 --json`).
- Después de `llenar.py` siempre hay que recalcular, porque openpyxl borra los valores calculados. Los temporales van a `%TEMP%\ensayos-electricos` (o a `ENSAYOS_TEMP`).
- Este plugin no certifica equipos. El veredicto es un apoyo a la revisión del ingeniero responsable.

## Mantenimiento

La fuente canónica es el proyecto `plantillas_ensayos_transformadores` del espacio compartido. Cuando cambie un libro allí, volver a copiarlo a `plantillas/`, ejecutar `python scripts/catalogo.py construir` y subir la versión en ambos `plugin.json`.
