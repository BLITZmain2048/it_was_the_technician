# Gu?a de generadores

Dependencia: Python 3.10+ y openpyxl. LibreOffice es opcional para generar, necesario para rec?lculo automatizado.

`scripts/lib/xl_lib.py` es copia literal. API: `Book(code,title,purpose,steps)`, `sec(text)`, `kv(key,label,unit,value,fmt,calc,dv)`, `norm(name,title,sub)`, `Norm.param(key,label,value,fmt,note,editable)`, `Norm.check(param,point,meas,ref,kind,lo,hi,crit,cl,ver,note)`, `finalize(book,path)`. `put(ws,addr,value,kind,fmt)` distingue in, crit, calc, link, label, note. `dv_list` agrega selector; `title_bar` y `section` dan formato. Consultar firmas exactas en la copia.

`build_all.py --salida DESTINO [--ejemplo todos|base|gen_TR-18|gen_SP-01]` adapta el mapa original de 16 libros y a?ade dos ejemplos representativos con auxiliares locales. Los auxiliares reciben ENSAYOS_SALIDA del lanzador; ejecutarlos a trav?s del lanzador. Los ejemplos individuales tambi?n aceptan --salida. `--sobrescribir` es obligatorio para destinos con libros existentes y para plantillas/. Los generadores no recalculan ni publican autom?ticamente.

1. Definir ID ?nico, alcance, normas contractuales y reservas sin inventar criterios.
2. Copiar un ejemplo a c?digo nuevo, mantener identificaci?n y selector de normas.
3. Registrar entradas con put(kind="in") y l?mites con kind="crit". Preservar cero real y distinguirlo del vac?o.
4. Crear c?lculos con referencias y guardas de datos; evitar funciones posteriores a Excel 2007 y v?nculos externos.
5. Generar en destino separado, recalcular, abrir y revisar cada hoja; construir cat?logo.
6. QA: contraste num?rico independiente, borde inclusivo, NO CUMPLE, recuperaci?n, l?mite vac?o, cadena vac?a, medici?n ausente, cero v?lido, criterios VERIFICAR, independencia de normas y veredicto contractual; revisar validaciones, gr?ficos y formato impreso.

No usar la biblioteca base sin revisar sus guardas heredadas. Los auxiliares TR/SP ilustran correcciones locales posteriores. Mantener reservas y evidencias en QA.
