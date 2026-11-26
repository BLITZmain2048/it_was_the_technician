---
name: consulta-normativa
description: Responde consultas técnicas de normativa eléctrica chilena e internacional (IEC, IEEE, NTSyCS, RIC/SEC, D.S. MMA) aplicada a ensayos, equipos de potencia, alta tensión y máquinas, indicando cláusula, límite y estado CONTRASTADO/VERIFICAR del criterio. Úsala cuando el usuario pregunte "qué dice la norma", "cuál es el límite", "tolerancia de…", "qué norma aplica en Chile", "IEC vs IEEE" o pida justificar un criterio de una plantilla.
---

# Consulta normativa

## Rutas

`RAIZ` = dos niveles sobre este archivo. Fuentes internas, en este orden:

1. `RAIZ/references/estado_verificacion.md`: criterios CONTRASTADO frente a VERIFICAR, reservas y normas faltantes.
2. `RAIZ/data/catalogo.json`: las `verificaciones` de cada libro, con cláusula, criterio y estado (`python RAIZ/scripts/catalogo.py mostrar <ID>`).
3. `references/marco_normativo.md` (junto a este archivo): mapa de normas por tema y alcance en Chile.

## Reglas de respuesta

1. **Pedir el contexto que falte** antes de responder un límite: equipo y tensión (Um), etapa (tipo, rutina, recepción o campo), normativa contractual y edición, cuando el límite cambia entre ediciones (por ejemplo, IEEE C57.104-2008 frente a 2019 o IEC 60076-3 de 2000 frente a 2013).
2. **Indicar siempre la fuente y el estado**:
   - CONTRASTADO: coincide con una fuente secundaria pública que se pudo revisar.
   - VERIFICAR: viene de conocimiento técnico general. Decir de forma explícita que debe confirmarse con la copia oficial.
   - Nunca presentar un criterio VERIFICAR como cita textual de la norma ni inventar números de cláusula. Si no se conoce la cláusula, escribir «cláusula por confirmar».
3. **Buscar en la web cuando haya herramienta**, para vigencia y fuentes públicas: CEN, SEC, CNE, BCN (leychile.cl), MMA y resúmenes de fabricantes o universidades. Las normas IEC e IEEE son de pago: si el usuario no aporta el PDF, no afirmar texto literal.
4. **Separar norma de práctica**: IEC 60076-18 e IEEE C57.149 no fijan límites numéricos de FRA, y los umbrales de factor R o CC son de práctica (DL/T 911). Del mismo modo, los límites de tan δ en campo son de guía (IEEE C57.152) y no criterios de aceptación de fábrica.
5. **Descartar malas ideas con fundamento**. Ejemplos: aplicar NCh Elec 4/2003 a una instalación nueva (se reemplazó por los pliegos RIC del D.S. 8/2019, y hay que confirmar la vigencia); evaluar un transformador IEC con límites IEEE; usar el triángulo de Duval sin gases suficientes; dar por bueno un PI con IR muy alto y limitado por el instrumento.
6. **Comparar IEC frente a IEEE en tabla** cuando la pregunta lo amerite: magnitud, IEC, IEEE, Chile y comentario.
7. **Proponer el siguiente paso**: qué plantilla del plugin evalúa ese criterio y qué documento conviene aportar para pasar de VERIFICAR a CONTRASTADO. Si el usuario aporta una norma, sugerir que se registre en `01_fuentes/` con su procedencia y se actualicen los estados.

## Formato

Primero la respuesta directa (límite o criterio), luego el fundamento con norma, cláusula y estado, después los matices y advertencias, y al final las fuentes consultadas. Usar español neutro.
