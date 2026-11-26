"""J09: auxiliares propios. No modifica el generador común."""
from pathlib import Path
import sys, math, datetime, json
from copy import copy
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.workbook.properties import CalcProperties

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/lib'))
from xl_lib import Book, Norm, put, section, title_bar, dv_list, CENTER, WRAP, F_HDR, FILL_HDR, BORDER
OUT = Path(__import__('os').environ['ENSAYOS_SALIDA'])
TEST = OUT / 'evidencias'
for p in (OUT, TEST): p.mkdir(parents=True, exist_ok=True)

def link(ref):
    """Preserva un cero real y un vacío, incluso después de guardar/reabrir."""
    return f'=IF(ISNUMBER({ref}),{ref},"")'

def guarded(refs, expr, cond='TRUE'):
    refs = list(refs)
    # AND evalúa también condiciones que contienen operaciones sobre "".
    # El IF exterior comprueba integridad antes de cualquier aritmética.
    return f'=IF(COUNT({",".join(refs)})<>{len(refs)},"",IF({cond},{expr},""))'

def textlink(ref):
    return f'=IF({ref}="","",{ref})'

def numeric_validation(ws, addr, low=0, high=1e12, integer=False):
    v = DataValidation(type='whole' if integer else 'decimal', operator='between',
                       formula1=str(low), formula2=str(high), allow_blank=True)
    v.showErrorMessage = True
    v.errorTitle = 'Entrada fuera del dominio'
    v.error = 'Ingrese un número dentro del intervalo indicado o deje la celda vacía.'
    ws.add_data_validation(v); v.add(addr)

def heading(ws, row, labels):
    for i, label in enumerate(labels, 1):
        c=put(ws, f'{chr(64+i)}{row}', label, 'calc', align=CENTER)
        c.font=F_HDR; c.fill=FILL_HDR
    ws.row_dimensions[row].height=38

class SPBook(Book):
    def __init__(self, code, title, purpose, norms, warnings):
        super().__init__(code, title, purpose)
        self.norm_names=norms
        self.warnings=warnings
        self.checks=[]; self.expected={}; self.assumptions=''; self.reserves=''; self.pending=''
        self.id_block()
        self.c=self.wb.create_sheet('Calculo')
        for col,w in zip('ABCDEF',[56,12,24,22,22,22]): self.c.column_dimensions[col].width=w
        title_bar(self.c, f'{code} — CÁLCULO', 'Resultados por fórmula. Un valor ausente permanece vacío.',6)
        self.cr=4; self.ck={}

    def id_block(self, extra=None):
        self.sec('IDENTIFICACIÓN DEL ESTUDIO / EQUIPO')
        for k,label,value in [('cliente','Cliente / proyecto','Proyecto ejemplo SpA'),('ubic','Instalación / punto','S/E Ejemplo — PCC'),('serie','Código de equipo / estudio',self.code+'-EJEMPLO'),('ensayista','Ingeniero responsable','Ingeniero Ejemplo')]:
            self.kv(k,label,'',value)
        self.kv('fecha','Fecha del estudio','dd-mm-aaaa',datetime.date(2026,10,11),'dd-mm-yyyy')
        self.kv('norma_aplic','Normativa contractual aplicable','',self.norm_names[0],dv=self.norm_names)
        self.kv('fuente','Origen de datos / revisión','', 'EJEMPLO sintético autoconsistente; sobrescribir')

    def kv(self,key,label,unit,value,fmt='0.000',dv=None,calc=False,note=None,domain=None,crit=False):
        r=super().kv(key,label,unit,value,fmt,dv,calc,None)
        if note:
            self.d.merge_cells(start_row=r,start_column=4,end_row=r,end_column=6)
            put(self.d, f'D{r}',note,'note',align=WRAP)
        if crit: put(self.d,f'C{r}',value,'crit',fmt)
        if isinstance(value,(int,float)) and not isinstance(value,bool) and not calc:
            numeric_validation(self.d,f'C{r}',*(domain or (0,1e12)))
        return r

    def calc(self,key,label,unit,formula,note='',expected=None,fmt='0.000'):
        r=self.cr
        put(self.c,f'A{r}',label,'label'); put(self.c,f'B{r}',unit,'label')
        put(self.c,f'C{r}',formula,'link' if 'Datos!' in formula else 'calc',fmt)
        self.c.merge_cells(start_row=r,start_column=4,end_row=r,end_column=6)
        put(self.c,f'D{r}',note,'note',align=WRAP)
        ref=f"Calculo!$C${r}"; self.ck[key]=ref; self.cr+=1
        if expected is not None: self.expected[f'Calculo!C{r}']=expected
        return ref

    def norm(self,name,title=None,sub=None,short=None):
        n=SPNorm(self,name,title or name,sub or 'Verificaciones de diseño / comparación. Todos los criterios: VERIFICAR.')
        self.norms.append(n); return n

    def _instrucciones(self):
        ws=self.inst
        for col,w in zip('ABC',[4,36,105]): ws.column_dimensions[col].width=w
        title_bar(ws,f'{self.code} — {self.title}', 'Plantilla de cálculo / verificación en español',3)
        lines=[('Propósito',self.purpose),('Paso 1','Sobrescriba los datos de EJEMPLO en amarillo y texto azul. No son mediciones de una instalación real.'),('Paso 2','Revise los límites celestes y su edición, alcance y período. Un límite vacío significa criterio ausente, nunca cero.'),('Paso 3','Elija la normativa contractual en Datos. Resumen usa únicamente esa hoja para el veredicto global.'),('Lectura de resultados','CUMPLE / NO CUMPLE comparan exclusivamente los datos y límites cargados. OBSERVAR indica dato, criterio o alcance pendiente. INFORMATIVO indica cálculo sin requisito.'),('Amarillo / azul','Entradas que el usuario completa.'),('Celeste / azul','Parámetros y límites editables. No convierta un valor de ejemplo en norma.'),('Negro / verde','Negro: fórmula local. Verde: referencia a otra hoja. No modificar fórmulas.'),('VERIFICAR','Todos los criterios de J09 requieren confirmación contra la copia oficial y especificación contractual. Ninguno se rotula CONTRASTADO.'),('Vacíos y cero','Los enlaces conservan los vacíos al recalcular y reabrir. Una medición ausente da OBSERVAR. Un cero numérico ingresado es un dato real y puede dar NO CUMPLE.'),('Normas nacionales','Numerales y edición chilena deben confirmarse. Los criterios heredados IEC/IEEE se identifican como comparación equivalente; no acreditan cumplimiento legal nacional.'),('Uso profesional','El ingeniero debe comprobar topología, hipótesis, calidad de registros y capacidades garantizadas antes de emitir el estudio.')]
        lines += [('Advertencia',w) for w in self.warnings]
        for r,(a,t) in enumerate(lines,4):
            put(ws,f'B{r}',a,'label',bold=True,align=WRAP); put(ws,f'C{r}',t,'label',align=WRAP)
            ws.row_dimensions[r].height=max(34, math.ceil(len(t)/105)*16+8)

    def _resumen(self):
        ws=self.wb.create_sheet('Resumen'); ws.sheet_view.showGridLines=False
        for col,w in zip('ABCDEFGH',[40,12,14,14,16,16,18,30]): ws.column_dimensions[col].width=w
        title_bar(ws,f'{self.code} — RESUMEN', 'Veredicto provisional con criterios VERIFICAR. Selección contractual en Datos.',8)
        ws.merge_cells('B4:H4'); put(ws,'A4','Estudio / instalación','label',bold=True)
        put(ws,'B4',f'={self.key["serie"]}&" / "&{self.key["ubic"]}','link')
        ws.merge_cells('B5:H5'); put(ws,'A5','Normativa elegida','label',bold=True)
        put(ws,'B5',textlink(self.key['norma_aplic']),'link')
        heading(ws,7,['Normativa / hoja','CUMPLE','NO CUMPLE','OBSERVAR','INFORMATIVO','Sin medición','VERIFICAR','VEREDICTO'])
        for r,n in enumerate(self.norms,8):
            put(ws,f'A{r}',n.ws.title,'label',bold=True)
            rr=f"'{n.ws.title}'!$I${n.first}:$I${n.last}"
            for col,status in [('B','CUMPLE'),('C','NO CUMPLE'),('D','OBSERVAR'),('E','INFORMATIVO')]:
                put(ws,f'{col}{r}',f'=COUNTIF({rr},"{status}")','calc','0',align=CENTER)
            put(ws,f'F{r}',f'=COUNTIF(\'{n.ws.title}\'!$D${n.first}:$D${n.last},"")','calc','0',align=CENTER)
            put(ws,f'G{r}',f'=COUNTIF(\'{n.ws.title}\'!$L${n.first}:$L${n.last},"VERIFICAR")','calc','0',align=CENTER)
            put(ws,f'H{r}',f'=IF(C{r}>0,"NO CUMPLE",IF(D{r}>0,"OBSERVAR",IF(B{r}>0,"CUMPLE","INFORMATIVO")))','calc',bold=True,align=CENTER)
        end=7+len(self.norms); r=end+2
        put(ws,f'A{r}','VEREDICTO GLOBAL','label',bold=True); ws.merge_cells(f'B{r}:D{r}')
        put(ws,f'B{r}',f'=IF(COUNTIF(A8:A{end},{self.key["norma_aplic"]})=1,INDEX(H8:H{end},MATCH({self.key["norma_aplic"]},A8:A{end},0)),"OBSERVAR")','calc',bold=True,align=CENTER)
        self.global_cell=f'B{r}'
        for i,t in enumerate(['OBSERVAR tiene prioridad sobre CUMPLE cuando faltan datos o criterios. NO CUMPLE corresponde a una comparación evaluable que excede un límite real.', 'Las capacidades de fabricante y los supuestos de diseño se identifican en cada fila. VERIFICAR impide interpretar este libro como certificación normativa.', 'Cambie la normativa en Datos para ver el resultado contractual. Las demás hojas conservan su evaluación independiente.'],r+2):
            ws.merge_cells(start_row=i,start_column=1,end_row=i,end_column=8); put(ws,f'A{i}',t,'note',align=WRAP); ws.row_dimensions[i].height=32
        self._cf_verdict(ws,f'H8:H{end}'); self._cf_verdict(ws,self.global_cell)

    def save(self,name):
        for n in self.norms: n.finish_cf()
        self._resumen(); self._instrucciones()
        for ws in self.wb:
            ws.sheet_view.showGridLines=False
            ws.sheet_properties.tabColor={'Datos':'FFC000','Resumen':'00B050','Instrucciones':'7F7F7F','Calculo':'70AD47'}.get(ws.title,'2F5597')
            ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0
            ws.page_setup.paperSize=ws.PAPERSIZE_A3 if ws.title in self.norm_names else ws.PAPERSIZE_A4
            ws.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
            ws.page_margins.left=ws.page_margins.right=0.25; ws.page_margins.top=ws.page_margins.bottom=0.35
            ws.oddFooter.center.text=f'{self.code} / &A / Página &P de &N'; ws.oddFooter.center.size=8
            # Títulos y secciones fusionados para evitar el recorte de A1 por celdas contiguas.
            maxcol=13 if ws.title in self.norm_names else (8 if ws.title=='Resumen' else 3 if ws.title=='Instrucciones' else 6)
            for rr in (1,2):
                if not any(str(x)==f'A{rr}:{chr(64+maxcol)}{rr}' for x in ws.merged_cells.ranges):
                    ws.merge_cells(start_row=rr,start_column=1,end_row=rr,end_column=maxcol)
                ws.cell(rr,1).alignment=WRAP; ws.row_dimensions[rr].height=34 if rr==1 else 30
            for row in ws:
                rr=row[0].row
                if rr>2 and isinstance(row[0].value,str) and not row[0].value.startswith('=') and all(c.value is None for c in row[1:]):
                    ws.merge_cells(start_row=rr,start_column=1,end_row=rr,end_column=maxcol)
                for cell in row:
                    if cell.value is not None: cell.alignment=copy(WRAP) if cell.column not in (3,4,5,6,7,8,9,12) else copy(cell.alignment)
                if row[0].row>2:
                    if ws.title in self.norm_names:
                        h=58 if row[1].value is not None else 22
                    else: h=36
                    ws.row_dimensions[row[0].row].height=max(ws.row_dimensions[row[0].row].height or 0,h)
            ws.print_options.horizontalCentered=True
            ws.print_area=f'A1:{chr(64+maxcol)}{ws.max_row}'
            if not ws.freeze_panes: ws.freeze_panes='C4'
        for col,w in zip('ABCDEF',[54,12,24,20,20,20]): self.d.column_dimensions[col].width=w
        self.wb.calculation=CalcProperties(calcId=191029,fullCalcOnLoad=True,forceFullCalc=True)
        p=OUT/f'{self.code}_{name}.xlsx'; self.wb.save(p)
        meta={'id':self.code,'file':str(p), 'checks':self.checks,'expected':self.expected,'global_cell':self.global_cell,'norms':self.norm_names,'assumptions':self.assumptions,'reserves':self.reserves,'pending':self.pending}
        meta['extra_tests']=getattr(self,'extra_tests',[])
        (TEST/f'{self.code}_meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
        return p

class SPNorm(Norm):
    def __init__(self,*args):
        super().__init__(*args)
        for col,w in zip('ABCDEFGHIJKLM',[4,30,10,12,12,12,12,12,16,32,26,14,40]): self.ws.column_dimensions[col].width=w

    def header(self):
        super().header()
        self.ws.print_title_rows=f'{self.row-1}:{self.row-1}'

    def param(self,key,label,value=None,fmt='0.000',note=None,editable=True):
        super().param(key,label,value,fmt,None,editable)
        r=self.row-1
        if isinstance(value,str) and value.startswith('=') and '!' in value:
            self.ws[f'D{r}'].font=Font(name='Arial',size=10,color='006100')
        self.ws.merge_cells(start_row=r,start_column=5,end_row=r,end_column=13)
        put(self.ws,f'E{r}',note or 'VERIFICAR: confirmar valor, edición y ámbito de aplicación.','note',align=WRAP)
        self.ws[f'B{r}'].alignment=WRAP
        if editable and not (isinstance(value,str) and value.startswith('=')):
            numeric_validation(self.ws,f'D{r}',-1e9,1e9)
        return self.p[key]

    def check(self,label,meas,lo=None,hi=None,source=None,cl='',note='',point='PCC',info=False,missing=None,test_lo=None,test_hi=None):
        r=super().check(label,point,link(meas),kind='info' if info else 'rng',crit='Sin requisito: cálculo informativo.' if info else 'Comparación con límites ingresados; un límite requerido vacío da OBSERVAR.',cl=cl or 'Edición y numeral específico: confirmar.',note=note,ver='VERIFICAR')
        for col,val in [('G',lo),('H',hi)]:
            if val is not None: put(self.ws,f'{col}{r}',val if val.startswith('=') else link(val),'link' if '!' in val else 'calc','0.000')
        d,g,h=f'D{r}',f'G{r}',f'H{r}'
        if info: expr=f'=IF(ISNUMBER({d}),"INFORMATIVO","OBSERVAR")'
        else:
            required=[d]+([g] if lo is not None else [])+([h] if hi is not None else [])
            known=f'COUNT({",".join(required)})={len(required)}'
            if lo is None and hi is None: expr='="OBSERVAR"'
            else:
                tests=([f'{d}>={g}'] if lo is not None else [])+([f'{d}<={h}'] if hi is not None else [])
                if lo is not None and hi is not None: known+=f',{g}<={h}'
                expr=f'=IF(AND({known}),IF(AND({",".join(tests)}),"CUMPLE","NO CUMPLE"),"OBSERVAR")'
        self.ws[f'I{r}']=expr
        bound=h if hi is not None else g
        self.ws[f'E{r}']=link(bound) if not info and (hi is not None or lo is not None) else None
        self.ws[f'F{r}']=f'=IF(COUNT({d},E{r})=2,{d}-E{r},"")'
        def full(ref): return ref if not ref or '!' in ref else f"'{self.ws.title}'!{ref}"
        self.b.checks.append({'sheet':self.ws.title,'row':r,'label':label,'info':info,'lo':full(test_lo or lo),'hi':full(test_hi or hi),'missing':missing or source})
        return r
