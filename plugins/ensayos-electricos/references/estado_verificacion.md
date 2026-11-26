# Estado de verificaci?n del n?cleo

Se conserva el estado heredado, sin validar nuevamente normas ni elevar criterios a CONTRASTADO. Las notas QA posteriores complementan el documento inicial; las reservas espec?ficas por ID figuran en el cat?logo y el inventario.

CONTRASTADO significa coincidencia con fuente secundaria, no certificaci?n del texto oficial. VERIFICAR exige aportar edici?n oficial, cl?usula, contrato y l?mites del fabricante aplicables. Las hojas Chile requieren confirmar el numeral nacional y su aplicaci?n contractual.

Para los 90 libros ampliados consultar las filas por ID en [QA](qa/QA_J12.md) y restantes QA_J*.md: incluyen supuestos, reservas y documentos pendientes. No extrapolar l?mites de un ?rea a otra.

# Plantillas Excel de ensayos de transformadores — guía y estado de verificación

Fecha de elaboración: 11-10-2026. Cada libro corresponde a **un ensayo**; dentro de cada libro hay **una hoja por normativa**
(IEC, IEEE y Chile; en FRA además DL/T 911) y una hoja `Resumen` con el veredicto.

## Estructura común de cada libro

| Hoja | Contenido |
| --- | --- |
| `Instrucciones` | Propósito, pasos, código de colores y advertencias. |
| `Datos` | Datos de placa + mediciones. Celdas amarillas con texto azul = lo que usted ingresa. Trae un **ejemplo** (30 MVA, 110/13,8 kV) que debe sobrescribir. Incluye el selector **«Normativa contractual aplicable»**. |
| Hojas de normativa | Parámetros del criterio (celeste, editables), una fila por verificación con valor medido, referencia, desviación, límites, **RESULTADO** (CUMPLE / NO CUMPLE / OBSERVAR / INFORMATIVO), criterio aplicado, cláusula y **estado de verificación**. |
| `Resumen` | Conteos y veredicto por normativa; el veredicto global usa solo la normativa elegida en `Datos`. |

## Libros entregados

| N° | Libro | Normativa cargada |
| --- | --- | --- |
| 01 | Relación de transformación y grupo | IEC 60076-1 cl. 10/11.3 · IEEE C57.12.00/.90 · Chile (equivalente IEC) |
| 02 | Resistencia de devanados (corrección a θref, desequilibrio, vs fábrica) | IEC 60076-1 cl. 11.2 · IEEE C57.12.90 / C57.152 · Chile |
| 03 | Pérdidas y corriente en vacío (corrección de forma de onda) | IEC 60076-1 cl. 10/11.5 · IEEE C57.12.00 Tabla 19 · Chile |
| 04 | Impedancia de cortocircuito y pérdidas en carga (separación I²R / adicionales, θref IEC e IEEE) | IEC 60076-1 cl. 10/11.4 · IEEE C57.12.00 Tabla 19 · Chile |
| 05 | Resistencia de aislación, DAR, PI, núcleo | IEC (informativo) · IEEE C57.152 · Chile/práctica |
| 06 | Factor de potencia / tan δ y capacitancia | IEC (informativo) · IEEE C57.152 · Chile/práctica |
| 07 | Tensión aplicada e inducida | IEC 60076-3 · IEEE C57.12.00/.90 · Chile |
| 08 | Impulso atmosférico | IEC 60076-3 / 60060-1 · IEEE C57.12.00/.90 · Chile |
| 09 | Descargas parciales | IEC 60076-3 / 60270 · IEEE C57.12.00/.90 · Chile |
| 10 | Calentamiento (extrapolación de resistencia, corrección a P e I nominales, altitud) | IEC 60076-2 · IEEE C57.12.00/.90 · Chile |
| 11 | Nivel de ruido (K1, K2, L_pA, L_WA) | IEC 60076-10 · IEEE C57.12.90 / NEMA TR 1 · Chile (**D.S. 38/2011 MMA**) |
| 12 | FRA (CC, factor R, ASLE por banda; gráfico) | IEC 60076-18 · IEEE C57.149 · DL/T 911 · Chile |
| 13 | DGA (Duval 1, relaciones IEC, TDCG, tasas) | IEC 60599 · IEEE C57.104 · Chile |
| 14 | Aceite aislante (físico-químico, PCB) | IEC 60422 · IEEE C57.106 · Chile |
| 15 | Corriente de excitación a baja tensión (campo) | IEC (informativo) · IEEE C57.152 · Chile/práctica |
| 16 | Impedancia de secuencia cero | IEC 60076-1 cl. 11.6 · IEEE C57.12.90 · Chile |

## Estado de verificación de los criterios (leer antes de emitir un informe)

Las normas IEC e IEEE son de pago y no se pudieron consultar en su texto oficial. Cada fila indica su estado:

**CONTRASTADO** (coincide con una fuente secundaria pública consultada):

- IEC 60076-1: pérdidas, cada componente +15 %, totales +10 %; impedancia, tap principal ±10 % (Z < 10 %) y ±7,5 % (Z ≥ 10 %).
- IEEE C57.12.00: pérdidas en vacío +10 %, pérdidas totales +6 %; relación ±0,5 %.
- Guía de ensayos de campo MINEM (Perú, 2008): relación ±0,5 %, desequilibrio de resistencia 5 %, FP de aislación ≤ 0,5 % / 0,5–1,0 % / > 1,0 %, PI, aislación del núcleo, condiciones TDCG de IEEE C57.104.

**VERIFICAR** (cargado de conocimiento técnico general; confirmar con su copia oficial): todo lo demás, en especial:

- Tolerancias de impedancia en otras tomas y tolerancia de corriente de vacío IEC (+30 %).
- Tablas de niveles de aislación (IEC 60076-3 Tabla 2, IEEE C57.12.00 Tabla 4) transcritas de memoria; para Um > 245 kV ingrese los valores de su especificación.
- Duraciones, factores (1,58·Um/√3, 1,7·Um/√3) y límites de descargas parciales (250 pC IEC 2013; 500 pC IEEE) — **el límite de 100 pC a 1,2·Um/√3 es tentativo**.
- Límites de calentamiento (60/65/78 K IEC; 65/65/80 K IEEE), exponentes x e y.
- Forma de onda de impulso (T1, T2, sobreimpulso, tiempo al corte).
- Límites DL/T 911 (R_LF/R_MF/R_HF) y umbrales de CC para IEC 60076-18 / IEEE C57.149 (**esas normas no fijan límites numéricos**; se cargaron valores de práctica).
- IEC 60422 (Tabla 2), IEEE C57.106 e IEEE C57.104 (edición 2008; la 2019 usa percentiles por edad).
- Zonas del Triángulo de Duval 1 aproximadas por umbrales: contrastar con la figura de IEC 60599:2015.
- Coeficiente de corrección de temperatura del FP (aproximación exponencial) y factor de IR por 10 °C (2,0).
- D.S. 38/2011 MMA (55/45, 60/45, 65/50, 70/70 dB(A) por zona y período).
- Tolerancia de impedancia homopolar (±30 %, tentativa: es a convenir).

## Hoja «Chile NCh-SEC»

No se pudo confirmar el numeral de la serie NCh 2 (adopción de IEC 60076) ni protocolos SEC específicos para equipo de potencia. Por eso la hoja Chile **hereda los criterios IEC** (marcados VERIFICAR) y agrega lo nacional que sí se identificó:
D.S. 38/2011 MMA (ruido), corrección por altitud en calentamiento (celda editable), control de PCB (aceite). Los límites son editables para aplicar la especificación del mandante.

## Pendiente / fuera de alcance de esta entrega

- Ensayo de resistencia al cortocircuito (IEC 60076-5), respuesta dieléctrica (FDS/PDC), ensayos del cambiador bajo carga, bushings, TTCC/TTPP.
- Placa de pérdidas de distribución con requisitos SEC de eficiencia (se necesita el protocolo vigente).
- Triángulos y pentágonos de Duval 2–5 y otras razones (Rogers, Doernenburg).
