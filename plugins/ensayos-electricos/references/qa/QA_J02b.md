# QA J02b — TR-29, TR-30, PR-06 y regresión de datos ausentes

Todas las escrituras permanecen en la carpeta del proyecto. Temporales y perfil LibreOffice aislado: `02_trabajo/TR/_pruebas/J02b/`. TEMP/TMP de LibreOffice se redirigen allí; timeout 120 s por proceso y terminación de su árbol propio.

Se leyó íntegramente CONT_J02b y el encargo común. J02.md y J03.md no existen en la carpeta recibida: alcance recuperado del catálogo (filas TR-29/TR-30/PR-06 y sección 14), QA_J02, QA_J03 y generadores previos. Se informó esta ausencia al usuario. No se accedió a otras carpetas de trabajo ni a internet.

Modelo revisado: libros originales 01–16 y xl_lib.py/tests_a–e. Se reutiliza JBook de j02_comun por importación, con extensión propia, sin modificar xl_lib.py, j02_comun, j03_lib ni J04. Comparación independiente Python, tolerancia relativa 1e-6; fórmulas Excel 2007, sin macros ni enlaces externos. Valores de ejemplo sintéticos, criterios VERIFICAR. Los estados son provisionales hasta confirmar contrato/edición.

| ID | Archivo | Fórmulas | Errores tras recálculo | Pruebas negativas, borde y recuperación | VERIFICAR | Supuestos | Reservas / desviaciones | Pendientes |
|---|---|---:|---:|---|---:|---|---|---|
| PR-06 | `03_entregables/PR/PR-06_Correccion_atmosferica.xlsx` | 91 | 0 | tension_insuficiente: OK; borde_tension_corregida: OK; medicion_ausente: OK; humedad_ausente: OK; limite_exponente_ausente: OK; factor_humedad_ausente: OK; limite_nivel_ausente: OK; cero_presion_invalido: OK; borde_humedad_cero: OK; exponentes_cero_validos: OK; referencia_igual_ambiente: OK; aislamiento_interno_sin_correccion: OK; bajo_lluvia_no_automatizado: OK; magnitud_incoherente: OK; borde_rangos_inclusivos: OK; rango_densidad_violado: OK; rango_humedad_violado: OK; limite_inferior_ausente: OK; limite_superior_ausente: OK; confirmacion_sin_fuente: OK; selector_IEC 60060-1: OK; selector_Chile NCh-SEC: OK; retorno_ejemplo: OK | 20 | Ejemplo externo seco, impulso positivo de cresta; humedad absoluta medida y k/m/w ilustrativos ingresados. | No calcula k universal desde humedad ni exponentes desde geometría sin norma oficial. Rangos oficiales vacíos; resultado global OBSERVAR. Interno sin corrección y pruebas húmedas/mixtas bloqueadas. | IEC 60060-1 contractual, relación k(h/δ), exponentes, geometría y rangos de aplicación; numeral nacional. |
| TR-29 | `03_entregables/TR/TR-29_Evaluacion_economica_perdidas.xlsx` | 68 | 0 | precio_alto_cambia_ranking: OK; horas_inconsistentes: OK; perdida_negativa: OK; limite_factor_ausente: OK; medicion_perdida_ausente: OK; borde_tasas_iguales: OK; borde_descuento_cero: OK; directos_sin_doble_capitalizar: OK; factores_cero_validos: OK; empate: OK; selector_IEC 60076-20: OK; selector_Chile NCh-SEC: OK; retorno_ejemplo: OK | 12 | Tres ofertas de 30 MVA; perfil común constante y energía a fin de año; factores en USD/kW. | Ranking informativo; TOC parcial sin mantenimiento ni valor residual. No hay veredicto de eficiencia SEC. | IEC 60076-20 oficial y bases económicas/contractuales reales. |
| TR-30 | `03_entregables/TR/TR-30_Recepcion_SAT.xlsx` | 198 | 0 | control_01_adverso: OK; control_02_adverso: OK; control_03_adverso: OK; control_04_adverso: OK; control_05_adverso: OK; control_06_adverso: OK; control_07_adverso: OK; control_08_adverso: OK; control_09_adverso: OK; control_10_adverso: OK; control_11_adverso: OK; control_12_adverso: OK; control_13_adverso: OK; control_14_adverso: OK; control_15_adverso: OK; control_16_adverso: OK; control_17_adverso: OK; control_18_adverso: OK; limite_criterio_ausente: OK; medicion_estado_ausente: OK; evidencia_ausente_D: OK; evidencia_ausente_E: OK; evidencia_ausente_F: OK; exclusion_critica: OK; exclusion_sin_justificar: OK; exclusion_justificada: OK; acta_rechazada: OK; firma_ausente: OK; borde_aceptacion_documentada: OK; selector_IEC 60076: OK; selector_IEEE C57.93-C57.152: OK; selector_Chile NCh-SEC: OK; retorno_ejemplo: OK | 60 | Transformador de aceite de 30 MVA; 18 controles documentados de ejemplo. Firma mediante referencia de acta externa. | Checklist contractual a adaptar; sin tensiones dieléctricas automáticas. Bloquea exclusiones críticas y liberación sin evidencia. | IEC 60076 / IEEE C57.93 / C57.152 y plan SAT oficial, alcance, exclusiones y responsables autorizados. |

## Evidencia

- PR-06: OK: revisión de PDF real y PNG de todas las hojas. PDF: `02_trabajo/TR/_pruebas/J02b/PR-06/visual/PR-06_Correccion_atmosferica.pdf`. JSON de escenarios y valores Python: `02_trabajo/TR/_pruebas/J02b/PR-06/evidencia.json`.
  Controles antes/después preservados: DV=13, cobertura CF=89, gráficos=0. SHA-256: `ddefe74e672eecb6997b93ac850cbf9a2817a3d8ea7b86cb6137ab39ada97895`.
- TR-29: OK: revisión de PDF real y PNG de todas las hojas. PDF: `02_trabajo/TR/_pruebas/J02b/TR-29/visual/TR-29_Evaluacion_economica_perdidas.pdf`. JSON de escenarios y valores Python: `02_trabajo/TR/_pruebas/J02b/TR-29/evidencia.json`.
  Controles antes/después preservados: DV=29, cobertura CF=57, gráficos=1. SHA-256: `b30eb18dfc5c440b76869519f84b63b3f7393dbf5ef05bfe60cb7422462b2b67`.
- TR-30: OK: revisión de PDF real y PNG de todas las hojas. PDF: `02_trabajo/TR/_pruebas/J02b/TR-30/visual/TR-30_Recepcion_SAT.pdf`. JSON de escenarios y valores Python: `02_trabajo/TR/_pruebas/J02b/TR-30/evidencia.json`.
  Controles antes/después preservados: DV=64, cobertura CF=252, gráficos=0. SHA-256: `cd15d25e53b14567a42924a1bedb260b27f146c00f4d2537a9ebc303bc7ac8bd`.

## Revisión de TR-24..TR-28 y TM-01..TM-06

Se probaron ausencias en columnas de medición/referencia/límites y en las entradas numéricas de origen, con recálculo real. Se verifica cada fila dependiente; datos ausentes = OBSERVAR o INFORMATIVO.

| ID | Casos | Filas verificadas | Fallos antes | Fallos después | Cambio |
|---|---:|---:|---:|---:|---|
| TM-01 | 6 | 92 | 5 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TM-02 | 5 | 27 | 0 | 0 | Sin cambios. |
| TM-03 | 5 | 30 | 0 | 0 | Sin cambios. |
| TM-04 | 6 | 325 | 52 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TM-05 | 4 | 86 | 2 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TM-06 | 6 | 72 | 10 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TR-24 | 6 | 76 | 52 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TR-25 | 5 | 54 | 21 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TR-26 | 5 | 96 | 48 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TR-27 | 4 | 33 | 27 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |
| TR-28 | 4 | 42 | 24 | 0 | Libro y generador corregidos; ejemplo, controles y gráfico conservados. |

Causa: «—» ante ausencia de medida/referencia y límites bilaterales tratados como opcionales al quedar vacíos. Se protegen ambos límites requeridos y vínculos simples para conservar vacío distinto de cero. Las ramas INFORMATIVO por ensayo no aplicable se conservan.

Cambio esperado del ejemplo TM-06: IEEE C57.13!I10/I15 pasan de CUMPLE a OBSERVAR porque el límite mínimo IEEE estaba vacío. Resumen IEEE pasa de 8/1 a 6/3 (CUMPLE/OBSERVAR); el veredicto global permanece OBSERVAR. Las magnitudes calculadas no cambian.
Evidencia: `02_trabajo/TR/_pruebas/J02b/regresion/antes/resultados.json`, `despues/resultados.json` y `correcciones.json`. Copias anteriores, diferencias de fórmulas y verificaciones de ejemplo conservadas en `correccion/<ID>/`. QA_J02 y QA_J03 no se modifican.

Revisión visual adicional TM-06: PDF real y PNG de Datos, hojas normativas y Resumen inspeccionados. Los dos OBSERVAR IEEE y conteos 6/3 se muestran correctamente, sin textos cortados. Evidencia: `02_trabajo/TR/_pruebas/J02b/regresion/visual_TM-06/TM-06_Burden_Polaridad.pdf`. Los otros ocho ejemplos corregidos conservan sus valores y estructura visual; las nuevas guardas solo cambian los escenarios ausentes.

Revalidación de los escenarios originales de los nueve libros corregidos: 106 casos; 0 fallos y 0 errores. Incluye negativos, bordes, retorno del ejemplo y contraste Python declarado por cada generador. Se interceptó el guardado de sus QA para no modificar QA_J02/QA_J03. Evidencia: `02_trabajo/TR/_pruebas/J02b/regresion/casos_previos/resultados.json`.

## Verificación final de los 14 libros

| ID | Fórmulas | Errores | Criterios VERIFICAR | DV | CF (cobertura) | Gráficos |
|---|---:|---:|---:|---:|---:|---:|
| TR-24 | 105 | 0 | 28 | 22 | 121 | 0 |
| TR-25 | 126 | 0 | 24 | 21 | 108 | 0 |
| TR-26 | 209 | 0 | 39 | 23 | 168 | 0 |
| TR-27 | 199 | 0 | 27 | 64 | 120 | 0 |
| TR-28 | 100 | 0 | 27 | 20 | 120 | 0 |
| TR-29 | 68 | 0 | 12 | 29 | 57 | 1 |
| TR-30 | 198 | 0 | 60 | 64 | 252 | 0 |
| TM-01 | 258 | 0 | 37 | 7 | 160 | 0 |
| TM-02 | 213 | 0 | 15 | 5 | 72 | 1 |
| TM-03 | 96 | 0 | 18 | 4 | 84 | 0 |
| TM-04 | 560 | 0 | 106 | 10 | 436 | 0 |
| TM-05 | 171 | 0 | 30 | 8 | 129 | 0 |
| TM-06 | 173 | 0 | 33 | 12 | 144 | 0 |
| PR-06 | 91 | 0 | 20 | 13 | 89 | 0 |

## Dudas abiertas

1. Confirmar ediciones oficiales, numerales IEC/IEEE y adopción nacional chilena.
2. Aprobar moneda, factores A/B, precio de energía, perfil de carga, horizonte y tasas económicas coherentes.
3. Definir plan SAT, exclusiones justificadas y responsables/firma de liberación; la hoja no autoriza energizar.
4. Aportar IEC 60060-1 contractual: campo de aplicación, factores de humedad, exponentes m/w y rangos válidos.
5. Confirmar aislamiento externo/interno, geometría, forma de onda, polaridad y procedimiento húmedo/seco antes de corregir tensión.
