# it_was_the_technician

Marketplace privado con el plugin **ensayos-electricos** para Claude Code y Codex: 106 plantillas Excel de ensayos y cálculos eléctricos con evaluación IEC/IEEE/Chile, cinco skills, tres agentes y scripts Python para llenar, recalcular, dar el veredicto y auditar.

La documentación completa está en [plugins/ensayos-electricos/README.md](plugins/ensayos-electricos/README.md).

## Instalación

**Claude Code**

```
/plugin marketplace add BLITZmain2048/it_was_the_technician
/plugin install ensayos-electricos@ensayos-marketplace
```

**Codex**

```
codex plugin marketplace add BLITZmain2048/it_was_the_technician
```

Luego, en Codex, abrir `/plugins` y activar **Ensayos eléctricos**. Otra opción en Windows es ejecutar `plugins/ensayos-electricos/instalar_codex.ps1`.

Como el repositorio es privado, Git en ese equipo debe tener acceso a GitHub (por ejemplo, con `gh auth login`).

**Dependencias**: Python 3.9 o superior, `pip install -r plugins/ensayos-electricos/requirements.txt` y LibreOffice (opcional, para recalcular sin Excel).

## Advertencia

La mayoría de los criterios normativos están en estado **VERIFICAR**: se cargaron de conocimiento técnico general y no están contrastados con el texto oficial de IEC o IEEE. Ver `plugins/ensayos-electricos/references/estado_verificacion.md`. El plugin no certifica equipos.

## Origen

La fuente canónica es el proyecto `plantillas_ensayos_transformadores` del espacio Codex-Compartido. Para actualizar: volver a copiar los libros a `plugins/ensayos-electricos/plantillas/`, ejecutar `python scripts/catalogo.py construir` y subir la versión en `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` y `.claude-plugin/marketplace.json`.
