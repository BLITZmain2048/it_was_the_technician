# Formato de libros

Cada libro conserva sus f?rmulas originales. Instrucciones explica alcance, Datos contiene identificaci?n, selector contractual y mediciones; las hojas de normativa eval?an independientemente y Resumen decide seg?n la seleccionada. Puede haber Calculo, Criterios, tablas y gr?ficos auxiliares.

Heur?stica: fuente RGB 0000FF y relleno s?lido FFF2CC (entrada) o DDEBF7 (criterio editable), excluyendo f?rmulas, celdas combinadas subordinadas y toda Instrucciones (muestras de colores). Se incluyen celdas vac?as con estilo. Etiqueta: primer texto no f?rmula a la izquierda; si falta, texto superior en la misma columna. Unidad: ?ltimo texto a la izquierda cuando hay m?s de uno. En tablas la etiqueta puede repetirse: usar Hoja!Celda para identificaci?n inequ?voca. La etiqueta y unidad son ayudas heur?sticas, revisar visualmente antes de llenar tablas.

La tabla normativa usa A n?mero, B descripci?n, C punto, D medido, E referencia, F desviaci?n, G/H l?mites, I RESULTADO, J criterio, K cl?usula, L verificaci?n, M notas. GM-01 genera descripci?n y estado por f?rmula; se incluyen sus filas potenciales. RESULTADO: CUMPLE, NO CUMPLE, OBSERVAR, INFORMATIVO; algunos libros base usan ? o vac?o ante dato ausente. El resumen tiene variantes de siete y ocho columnas.

Un l?mite vac?o no equivale a cero: cuando es necesario debe dejar la evaluaci?n pendiente/OBSERVAR. Una medici?n ausente no debe producir aprobaci?n o rechazo. El auditor se?ala rechazos con l?mites usados vac?os como sospechosos; requiere revisi?n porque una f?rmula puede permitir un l?mite unilateral. Los libros base conservan su comportamiento heredado ?/vac?o. No se cambian f?rmulas para homogeneizarlos.

openpyxl no calcula: guardar elimina cach?s. Recalcular con LibreOffice o Excel y guardar antes del veredicto. El lector XML distingue cach? num?rica ausente de cadena vac?a calculada. Ning?n resultado reemplaza verificar criterios ni un informe firmado.
