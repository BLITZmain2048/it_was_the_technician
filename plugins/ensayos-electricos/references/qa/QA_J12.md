# QA J12 - Gestión y mantenimiento (GM)

Trabajo restringido a la carpeta del proyecto. Temporales: `02_trabajo/GM/_pruebas/`, por la restricción de escritura del encargo. Generadores propios en `02_trabajo/GM/`; generador compartido y libros existentes intactos.

Motor: LibreOffice headless con perfil aislado `02_trabajo/GM/_pruebas/lo_profile`, timeout 120 s. Cada entrega se guarda, recalcula, reabre, prueba y registra antes de continuar. Fórmulas Excel 2007. Todos los ejemplos son ficticios.

| ID | Archivo | Fórmulas | Errores | Pruebas negativas y límites | Criterios VERIFICAR | Supuestos | Reservas / desviaciones | Pendientes |
| --- | --- | ---: | ---: | --- | ---: | --- | --- | --- |
| GM-01 | `03_entregables\GM\GM-01_Tendencia_historica.xlsx` | 3035 | 0 | sobre_limite OK; restauracion_y_borde OK; limite_ausente OK; medicion_ausente OK; criterio_ausente OK; cero_real OK; cero_superado OK; limite_minimo OK; rango_borde OK; rango_incompleto OK; alerta_cambio OK; umbral_ausente OK; umbral_borde OK; fecha_repetida OK; selector_grafico OK; normativa_independiente OK | 6 | Un equipo; 60 registros; orden cronológico por ensayo/parámetro/unidad/norma; porcentaje relativo sobre valor anterior absoluto. Tasa por día. | Las alertas de cambio son de práctica. No se extrapolan límites entre normas. Ejemplo FP sin límite da OBSERVAR. Edición/numeral de TTR pendiente; por ello VERIFICAR. | Normas oficiales y umbrales del mandante por parámetro; numeral nacional chileno. |
| GM-02 | `03_entregables\GM\GM-02_Informe_ensayo_imprimible.xlsx` | 1030 | 0 | medicion_sobre_limite OK; restauracion_borde OK; limite_ausente OK; medicion_ausente OK; criterio_ausente OK; cero_valido OK; rango_incompleto OK; limite_minimo OK; desviacion OK; referencia_ausente OK; conteo_ausente OK; fuente_duplicada OK; resultado_fuente_adverso OK; norma_contractual_independiente OK; sin_detalle OK; fila_fuera_del_rango OK; formato_ocho_columnas OK; columna_obligatoria_ausente OK | 3 | Un equipo/ensayo; hasta 8 normas fuente, 5 hojas asignables y 12 verificaciones individuales. Conteos fuente y detalle no se suman. Informe A4 vertical de una página. | Adaptación por encabezados: 7 y 8 columnas verificados. Solo traslado validado de Resumen; no replica el cálculo del libro fuente. Resultados individuales numéricos MAX/MIN/RANGO o informativos; otras verificaciones quedan OBSERVAR. Más de 12 filas requiere anexo/división. | Confirmar formato corporativo, respaldo/edición de las normas, alcance de firma y numeral nacional. |
| GM-03 | `03_entregables\GM\GM-03_Indice_salud_informativo.xlsx` | 279 | 0 | limite_ausente OK; medicion_ausente OK; puntaje_ausente OK; peso_ausente OK; peso_negativo OK; peso_cero_excluye OK; pesos_todos_cero OK; bandas_desordenadas OK; puntaje_fuera_de_escala OK; puntajes_no_monotonos OK; borde_de_banda OK; cero_real OK; puntaje_cero_valido OK; valor_por_debajo_de_tabla OK; peso_editado OK; contexto_solo_informativo OK; restauracion OK | 18 | Seis parámetros de ejemplo; cuatro bandas inclusivas por parámetro, sin interpolación. Escala 0–100, pesos editables. Cobertura total requerida; peso cero excluye. | Versión segura de viabilidad C: indicador informativo, sin vocabulario de aprobación normativa. Bandas/pesos ficticios de práctica sin atribución a CIGRE. Promedio no diagnostica fallas ni vida remanente. | Aprobar metodología/pesos/tablas de empresa; confirmar edición y apartado CIGRE TB 761 y referencias nacionales. |

## Evidencia por plantilla

### GM-01

Características conservadas al recalcular: {'formulas': 3035, 'errores': 0, 'validaciones': 8, 'formatos_condicionales': 5, 'graficos': 1, 'verificar': 6}. Contraste Python independiente: tolerancia relativa 1e-6. Pruebas detalladas: `02_trabajo/GM/_pruebas/GM-01/pruebas.json`. Segunda apertura y recálculo del caso límite ausente comprobados.

PDFs y capturas: 02_trabajo\GM\_pruebas\GM-01\pdf\Instrucciones.pdf (2 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\Datos.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\Criterios.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\Calculo.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\IEEE.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\Chile.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\Resumen.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-01\pdf\Tendencia.pdf (1 página(s))

Conforme: hojas Datos, normativa/contexto, Resumen y demás hojas de soporte renderizadas; Informe A4 de una página y Tendencia revisados.

### GM-02

Características conservadas al recalcular: {'formulas': 1030, 'errores': 0, 'validaciones': 4, 'formatos_condicionales': 10, 'graficos': 0, 'verificar': 3}. Contraste Python independiente: tolerancia relativa 1e-6. Pruebas detalladas: `02_trabajo/GM/_pruebas/GM-02/pruebas.json`. Segunda apertura y recálculo del caso límite ausente comprobados.

PDFs y capturas: 02_trabajo\GM\_pruebas\GM-02\pdf\Instrucciones.pdf (2 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Datos.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Captura.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Mapeo.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Detalle.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Calculo.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\IEEE.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Chile.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Resumen.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-02\pdf\Informe.pdf (1 página(s))

Conforme: hojas Datos, normativa/contexto, Resumen y demás hojas de soporte renderizadas; Informe A4 de una página y Tendencia revisados.

### GM-03

Características conservadas al recalcular: {'formulas': 279, 'errores': 0, 'validaciones': 5, 'formatos_condicionales': 5, 'graficos': 0, 'verificar': 18}. Contraste Python independiente: tolerancia relativa 1e-6. Pruebas detalladas: `02_trabajo/GM/_pruebas/GM-03/pruebas.json`. Segunda apertura y recálculo del caso límite ausente comprobados.

PDFs y capturas: 02_trabajo\GM\_pruebas\GM-03\pdf\Instrucciones.pdf (2 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\Datos.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\Conversion.pdf (2 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\Calculo.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\Práctica.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\CIGRE.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\Chile.pdf (1 página(s)); 02_trabajo\GM\_pruebas\GM-03\pdf\Resumen.pdf (1 página(s))

Conforme: hojas Datos, normativa/contexto, Resumen y demás hojas de soporte renderizadas; Informe A4 de una página y Tendencia revisados.

## Dudas abiertas de ingeniería

- Confirmar las ediciones y cláusulas contractuales de los criterios históricos.
- Confirmar el numeral nacional chileno o documento del mandante; no se ha inventado ninguno.
- Definir umbrales de cambio entre campañas por parámetro y condiciones comparables de medición.
- Aprobar pesos y tablas de conversión del índice de salud de la empresa.
- Confirmar el formato de firma y alcance del informe; no equivale a certificación por este libro.

## Auditoría final

51 pruebas verificadas de nuevo sobre archivos recalculados guardados. Cero errores de fórmula en las tres entregas. Arial, validaciones, formato condicional, gráfico GM-01 y A4 vertical de una página GM-02 comprobados. Detalle: `02_trabajo/GM/_pruebas/auditoria_final.json`.

Inventario de fuentes: 100 libros inspeccionados; 95 conservan el hash. Los scripts J12 solo escriben sus carpetas GM y el QA J12.

Se observaron actualizaciones durante J12 en otros encargos: `03_entregables\IC\IC-01_Verificacion_instalacion_BT.xlsx`, `03_entregables\IC\IC-02_Coordinacion_proteccion_conductor.xlsx`, `03_entregables\IC\IC-03_Cuadro_cargas_demanda_maxima.xlsx`, `03_entregables\IC\IC-04_Dimensionamiento_grupo_electrogeno.xlsx`, `03_entregables\SP\SP-15_Medicion_transferencias_economicas.xlsx`. Se registran en lectura; no se modifican ni se consideran un fallo de los libros GM.
