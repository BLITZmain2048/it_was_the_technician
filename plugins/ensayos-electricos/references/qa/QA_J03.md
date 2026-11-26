# QA J03 — TM-01 a TM-06 y PR-06

Trabajo secuencial: cada plantilla se construye, recalcula, contrasta, somete a casos negativos y revisa visualmente antes de iniciar la siguiente.
Todas las escrituras permanecen en esta carpeta. Se usa `02_trabajo/TM/_pruebas/J03/` como alternativa interna a la ruta temporal externa. Perfil LibreOffice aislado en `lo_profile`; TEMP/TMP se redirigen a esa carpeta. Timeout 120 s.
Se importa la librería autorizada sin modificar `xl_lib.py`, los scripts originales ni los 16 libros existentes. Generación openpyxl conforme al encargo; recálculo LibreOffice. No macros, no enlaces externos, funciones Excel 2007. Arial y colores del modelo. VERIFICAR en todos los criterios.
Las comprobaciones numéricas usan Python independiente con tolerancia relativa 1e-6. Cada prueba parte de una copia del ejemplo; el libro entregado conserva el ejemplo bueno. Los cambios de entradas se recalculan realmente. Casos con criterios incompletos deben dar OBSERVAR.

| ID | Archivo | Fórmulas | Errores | Pruebas negativas, borde y recuperación | VERIFICAR | Supuestos | Reservas / desviaciones | Pendientes normativos |
| --- | --- | ---: | ---: | --- | ---: | --- | --- | --- |
| TM-01 | 03_entregables/TM/TM-01_TC_Error_Relacion_Angulo.xlsx | 258 | 0 | relación fuera de límite: NO CUMPLE; fase fuera de límite: NO CUMPLE; burden excesivo: NO CUMPLE; borde fase 10 min: CUMPLE; dato vacío: OBSERVAR y error vacío; 5P error compuesto excesivo: NO CUMPLE; 5P borde compuesto: CUMPLE; recuperación del ejemplo: CUMPLE en límites disponibles — todas OK | 95 | TC 600/5 A, burden 10/15 VA, FP 0,8; error +0,1 % y 5 min. Error compuesto separado. | Tabla IEC parcial y tabla IEEE vacía. Región IEEE se verifica mediante informe; no se sustituye por un rectángulo. Cobertura incompleta impide veredicto global CUMPLE. | Tablas completas IEC/IEEE, región TCF/RCF, ALF y condiciones de burden; numerales nacionales. |
| TM-02 | 03_entregables/TM/TM-02_TC_Excitacion_Punto_Codo.xlsx | 213 | 0 | Ek mayor al codo: NO CUMPLE; Rsec excesiva: NO CUMPLE; Ie sobre límite: NO CUMPLE; borde Ie 0,016 A: CUMPLE; clase C error excesivo: NO CUMPLE; clase C tensión insuficiente: NO CUMPLE; curva no creciente: codos vacíos; Ie vacía: codo vacío; núcleo con entrehierro: 45° no aplicable; recuperación del ejemplo: PX CUMPLE — todas OK | 16 | Interpolación log-log sin extrapolación; Vk aproximado por cruce entre muestras. Rsec Cu, 2 ohm a 20 °C; Tref 75 °C. | Se corrige el catálogo: 10/50 % es IEC, tangente 45° es IEEE sin entrehierro. No equipara clase C con Vk ni codo con saturación. IEEE permanece OBSERVAR sin informe. | Requisitos completos PX, ensayo clase C/burden, definición de núcleo y edición/numerales. |
| TM-03 | 03_entregables/TM/TM-03_Dimensionamiento_TC_Saturacion.xlsx | 96 | 0 | Vk insuficiente: NO CUMPLE; burden alto: NO CUMPLE; X/R alto: NO CUMPLE; remanencia alta: NO CUMPLE; borde Vk=Vkreq: CUMPLE; casos distintos: 51 pasa y 87 falla; Kr=1 inválido: salida vacía; corriente nominal vacía: salida vacía; X/R=0: sin división por cero; recuperación: diseño CUMPLE y estudio pendiente visible — todas OK | 19 | Modelo lineal conservador Kdc=1+X/R, Kr desfavorable, lazo Cu ida/retorno. Márgenes M51=1,1 y M87=1,3 ilustrativos; casos independientes. | Predimensionamiento con verificaciones de diseño; no calcula tiempo de saturación. Estudio transitorio pendiente mantiene OBSERVAR. Excluye diferencial de alta impedancia. | X/R por escenario, Kr certificado, requisito del relé y estudio transitorio; vigencia/edición IEC 60044-6 y norma sucesora aplicable. |
| TM-04 | 03_entregables/TM/TM-04_TT_Inductivo_Error_Angulo.xlsx | 560 | 0 | error excesivo: NO CUMPLE; ángulo excesivo: NO CUMPLE; burden excesivo: NO CUMPLE; factor tensión insuficiente: NO CUMPLE; duración insuficiente: NO CUMPLE; borde fase y burden: CUMPLE; clase sin tabla: OBSERVAR; tensión vacía: resultado vacío; recuperación ejemplo: criterios disponibles CUMPLE — todas OK | 107 | TT 110/√3 kV : 110/√3 V; seis puntos 80/100/120 % en 25/100 % de 50 VA. Factor 1,9 durante 8 h de ejemplo contractual. | Tabla IEC parcial; IEEE vacía y región documentada requerida. Ensayo integral factor de tensión y cobertura de clase pendientes: no se declara clase completa. | Tablas de clases, factores por neutro y duración, protocolo de calentamiento/exactitud; edición y numeral Chile. |
| TM-05 | 03_entregables/TM/TM-05_TT_Capacitivo_Ferroresonancia.xlsx | 171 | 0 | error tensión excesivo: NO CUMPLE; desfase excesivo: NO CUMPLE; variación C1 excesiva: NO CUMPLE; residuo a 20 ms excesivo: NO CUMPLE; sobretensión y amortiguación excesivas: NO CUMPLE; informe ferro adverso: NO CUMPLE; borde fase/sobretensión: CUMPLE; muestra residual vacía: OBSERVAR; tiempo no coincidente: OBSERVAR; recuperación ejemplo: criterios CUMPLE y ferro pendiente — todas OK | 43 | Divisor capacitivo ideal informativo. Residuos instantáneos referidos a cresta prefalla; seis muestras. Envolvente y tolerancias son ejemplos contractuales. | No se determina ferroresonancia con Excel. Se exige resultado de ensayo/estudio y cobertura oficial; ejemplos de límites no se presentan como tablas IEC. | Tablas IEC de exactitud/tipo transitorio y envolvente oficial; procedimiento, burden y matriz de ferroresonancia, norma Chile. |
| TM-06 | 03_entregables/TM/TM-06_Burden_Polaridad.xlsx | 173 | 0 | burden TC excesivo: NO CUMPLE; burden TT excesivo: NO CUMPLE; burden bajo: NO CUMPLE; polaridad invertida: NO CUMPLE; frecuencia distinta: NO CUMPLE; borde burden TC = placa: CUMPLE; polaridad no ensayada: OBSERVAR; P>S inválido: salida vacía; corriente vacía: OBSERVAR sin afectar otro circuito; recuperación: ambos burdens y polaridad CUMPLE — todas OK | 34 | Impedancia lineal, P medido para FP. TC carga a 5 A; TT carga a 110 V. Se registra polaridad independiente de V/I RMS. | No compara VA de inyección reducida directamente con placa. Rango mínimo 25 % es ejemplo contractual; validación de clase/linealidad pendiente mantiene OBSERVAR. | Rangos y FP por clase IEC/IEEE, linealidad de cargas electrónicas, protocolo de polaridad y numeral nacional. |

## Evidencia por plantilla

### TM-01
- Revisión visual: PDF y PNG de todas las hojas revisados; sin títulos, cifras ni notas cortadas.
- PDF real de LibreOffice: `02_trabajo/TM/_pruebas/J03/TM-01/visual/TM-01_TC_Error_Relacion_Angulo.pdf`; PNG por página y texto extraído en la misma carpeta.
- Evidencia numérica y resultados: `02_trabajo/TM/_pruebas/J03/TM-01/resultado_qa.json`.
- Controles antes/después de LibreOffice idénticos: {"Instrucciones": {"dv": 0, "cf_cells": 0, "charts": 0}, "Datos": {"dv": 4, "cf_cells": 0, "charts": 0}, "IEC 61869-2": {"dv": 1, "cf_cells": 12, "charts": 0}, "IEEE C57.13": {"dv": 1, "cf_cells": 13, "charts": 0}, "Chile TM": {"dv": 1, "cf_cells": 12, "charts": 0}, "Resumen": {"dv": 0, "cf_cells": 4, "charts": 0}}.
- SHA-256: `84aef6170ec470874f668d7c830fb7d6f402d563919e9d3064d3826386a30411`.
- Contraste Error +0,1 %: Datos!F34 = 0.099999999999989 (Python 0.1).
- Contraste RCF: Datos!G34 = 0.999000999000999 (Python 0.9990009990009991).
- Contraste Límite conocido: relación: IEC 61869-2!I38 = CUMPLE (Python CUMPLE).
- Contraste Tabla incompleta: punto 5 %: IEC 61869-2!I34 = OBSERVAR (Python OBSERVAR).

### TM-02
- Revisión visual: PDF y PNG de todas las hojas revisados; sin títulos, cifras ni notas cortadas.
- PDF real de LibreOffice: `02_trabajo/TM/_pruebas/J03/TM-02/visual/TM-02_TC_Excitacion_Punto_Codo.pdf`; PNG por página y texto extraído en la misma carpeta.
- Evidencia numérica y resultados: `02_trabajo/TM/_pruebas/J03/TM-02/resultado_qa.json`.
- Controles antes/después de LibreOffice idénticos: {"Instrucciones": {"dv": 0, "cf_cells": 0, "charts": 0}, "Datos": {"dv": 5, "cf_cells": 0, "charts": 0}, "Calculo": {"dv": 0, "cf_cells": 0, "charts": 0}, "Curva": {"dv": 0, "cf_cells": 0, "charts": 1}, "IEC 61869-2": {"dv": 0, "cf_cells": 5, "charts": 0}, "IEEE C57.13": {"dv": 0, "cf_cells": 5, "charts": 0}, "Chile TM": {"dv": 0, "cf_cells": 5, "charts": 0}, "Resumen": {"dv": 0, "cf_cells": 4, "charts": 0}}.
- SHA-256: `3f5286a972a37a8079a19608f4d11642a5936149468b04391830613398658d88`.
- Contraste Vk IEC: Calculo!C4 = 455.654115772463 (Python 455.65411577246334).
- Contraste Vk IEEE 45°: Calculo!C5 = 346.410161513776 (Python 346.41016151377556).
- Contraste Rsec a 75 °C: Calculo!C6 = 2.43137254901961 (Python 2.4313725490196076).
- Contraste Ie a Ek: Calculo!C7 = 0.016 (Python 0.015999999999999997).

### TM-03
- Revisión visual: PDF y PNG de todas las hojas revisados; sin títulos, cifras ni notas cortadas.
- PDF real de LibreOffice: `02_trabajo/TM/_pruebas/J03/TM-03/visual/TM-03_Dimensionamiento_TC_Saturacion.pdf`; PNG por página y texto extraído en la misma carpeta.
- Evidencia numérica y resultados: `02_trabajo/TM/_pruebas/J03/TM-03/resultado_qa.json`.
- Controles antes/después de LibreOffice idénticos: {"Instrucciones": {"dv": 0, "cf_cells": 0, "charts": 0}, "Datos": {"dv": 4, "cf_cells": 0, "charts": 0}, "Calculo": {"dv": 0, "cf_cells": 0, "charts": 0}, "IEC 61869-2": {"dv": 0, "cf_cells": 6, "charts": 0}, "IEC 60044-6": {"dv": 0, "cf_cells": 6, "charts": 0}, "Chile TM": {"dv": 0, "cf_cells": 6, "charts": 0}, "Resumen": {"dv": 0, "cf_cells": 4, "charts": 0}}.
- SHA-256: `59285cd8bec034147a2aa2cf6fb1ddb549cc344c0c0c71a59fad94797a4c9d5b`.
- Contraste R lazo: Calculo!C6 = 1.362088 (Python 1.3620880000000002).
- Contraste Z secundario: Calculo!C10 = 6.08165218667954 (Python 6.081652186679537).
- Contraste Vkreq 51: Calculo!C18 = 1379.77483985292 (Python 1379.77483985292).
- Contraste Vkreq 87: Calculo!C19 = 2174.19065673793 (Python 2174.190656737934).
- Contraste Kdc finito 51: Calculo!C16 = 8.92120423649238 (Python 8.92120423649238).

### TM-04
- Revisión visual: PDF y PNG de todas las hojas revisados; sin títulos, cifras ni notas cortadas.
- PDF real de LibreOffice: `02_trabajo/TM/_pruebas/J03/TM-04/visual/TM-04_TT_Inductivo_Error_Angulo.pdf`; PNG por página y texto extraído en la misma carpeta.
- Evidencia numérica y resultados: `02_trabajo/TM/_pruebas/J03/TM-04/resultado_qa.json`.
- Controles antes/después de LibreOffice idénticos: {"Instrucciones": {"dv": 0, "cf_cells": 0, "charts": 0}, "Datos": {"dv": 7, "cf_cells": 0, "charts": 0}, "Calculo": {"dv": 0, "cf_cells": 0, "charts": 0}, "IEC 61869-3": {"dv": 1, "cf_cells": 35, "charts": 0}, "IEEE C57.13": {"dv": 1, "cf_cells": 36, "charts": 0}, "Chile TM": {"dv": 1, "cf_cells": 35, "charts": 0}, "Resumen": {"dv": 0, "cf_cells": 4, "charts": 0}}.
- SHA-256: `8bbb5438a9aa84c2b6eb5f93fa36c0e8374f58951500f5832d80dddf2f08ec40`.
- Contraste Error de tensión: Datos!H35 = 0.099999999999989 (Python 0.1).
- Contraste RCF: Datos!I35 = 0.999000999000999 (Python 0.9990009990009991).
- Contraste Factor tensión: Calculo!C4 = 1.9 (Python 1.9).

### TM-05
- Revisión visual: PDF y PNG de todas las hojas revisados; sin títulos, cifras ni notas cortadas.
- PDF real de LibreOffice: `02_trabajo/TM/_pruebas/J03/TM-05/visual/TM-05_TT_Capacitivo_Ferroresonancia.pdf`; PNG por página y texto extraído en la misma carpeta.
- Evidencia numérica y resultados: `02_trabajo/TM/_pruebas/J03/TM-05/resultado_qa.json`.
- Controles antes/después de LibreOffice idénticos: {"Instrucciones": {"dv": 0, "cf_cells": 0, "charts": 0}, "Datos": {"dv": 6, "cf_cells": 0, "charts": 0}, "Calculo": {"dv": 0, "cf_cells": 0, "charts": 0}, "IEC 61869-5": {"dv": 1, "cf_cells": 15, "charts": 0}, "Chile TM": {"dv": 1, "cf_cells": 15, "charts": 0}, "Resumen": {"dv": 0, "cf_cells": 3, "charts": 0}}.
- SHA-256: `9080d9a4d315441866e7b854eaa1521435b1da4e9fb28ce358b0374a93f33e80`.
- Contraste Error CVT: Calculo!C4 = 0.2 (Python 0.2).
- Contraste C equivalente: Calculo!C5 = 4523.96355353075 (Python 4523.963553530752).
- Contraste V tap ideal: Calculo!C6 = 5757.72090777262 (Python 5757.720907772624).
- Contraste Residuo a 20 ms: Calculo!B16 = 4 (Python 4).

### TM-06
- Revisión visual: PENDIENTE inspección de PNG
- PDF real de LibreOffice: `02_trabajo/TM/_pruebas/J03/TM-06/visual/TM-06_Burden_Polaridad.pdf`; PNG por página y texto extraído en la misma carpeta.
- Evidencia numérica y resultados: `02_trabajo/TM/_pruebas/J03/TM-06/resultado_qa.json`.
- Controles antes/después de LibreOffice idénticos: {"Instrucciones": {"dv": 0, "cf_cells": 0, "charts": 0}, "Datos": {"dv": 12, "cf_cells": 0, "charts": 0}, "Calculo": {"dv": 0, "cf_cells": 0, "charts": 0}, "IEC 61869": {"dv": 0, "cf_cells": 11, "charts": 0}, "IEEE C57.13": {"dv": 0, "cf_cells": 11, "charts": 0}, "Chile TM": {"dv": 0, "cf_cells": 11, "charts": 0}, "Resumen": {"dv": 0, "cf_cells": 4, "charts": 0}}.
- SHA-256: `b8cee80cfba1e74cf1e1358d89b3562f4321daa871c93552ee139d5682a22125`.
- Contraste Burden TC a nominal: Calculo!H5 = 10 (Python 10).
- Contraste Burden TT a nominal: Calculo!H6 = 60.5 (Python 60.5).
- Contraste FP TC: Calculo!D5 = 0.8 (Python 0.8).
- Contraste Z TT: Calculo!E6 = 200 (Python 200).
- Contraste X TC: Calculo!G5 = 0.24 (Python 0.24).

## Dudas abiertas de ingeniería
- Confirmar edición contractual de IEC 61869-2/-3/-5 y IEEE C57.13, con tablas completas de clases y condiciones de carga.
- Definir burden, factor de potencia, puntos de corriente/tensión y uso de cada núcleo de TC/TT.
- Aportar requisitos PX y ensayos de clase C; Vk no es la tensión de clase C.
- Confirmar X/R de falla, remanencia, tiempos, lógica del relé y exigencias distintas de sobrecorriente/diferencial.
- Aportar envolvente transitoria y evidencia de estudio/ensayo de ferroresonancia para el TT capacitivo.
- Confirmar edición contractual IEC 60060-1, alcance de corrección y exponentes m/w para geometría y forma de onda.
- Confirmar adopción/numeral nacional chileno aplicable a cada prueba y especificación del mandante.
