"""J01: extensión local. No modifica la biblioteca ni los libros de referencia."""
from pathlib import Path
import sys, datetime, json, math, subprocess, shutil, re, zipfile
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/lib'))
sys.dont_write_bytecode=True
from xl_lib import *
from openpyxl import load_workbook
from openpyxl.chart import ScatterChart, Series, Reference
from openpyxl.workbook.properties import CalcProperties
_base_put=put
def put(ws,addr,value,kind='calc',fmt=None,bold=False,align=None):
    if isinstance(value,str) and value.startswith('=') and '!' in value and kind=='calc': kind='link'
    return _base_put(ws,addr,value,kind,fmt,bold,align)

OUT = Path(__import__('os').environ['ENSAYOS_SALIDA'])
TMP = OUT / 'evidencias'
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
LO = Path('C:/Program Files/LibreOffice/program/soffice.exe')
PDFTOPPM = Path(__import__('os').environ.get('PDFTOPPM') or __import__('shutil').which('pdftoppm') or 'pdftoppm')

class JBook(Book):
    def __init__(self, code, title, purpose, names, warnings):
        super().__init__(code, f'{code} - {title}', purpose,
            ['Los datos son un ejemplo didáctico autoconsistente; sobrescríbalos. No son un certificado de ensayo.',
             'Confirme edición, numeral, clase de equipo y contrato. Todos los criterios no contrastados quedan VERIFICAR.',
             'Si falta una entrada o un límite necesario, el resultado queda vacío y el resumen indica OBSERVAR.',
             'El resultado CUMPLE se refiere únicamente a los criterios cargados; no autoriza emitir un informe sin verificarlos.'] + warnings)
        self.norm_names=names
        self.meta={'code':code, 'tests':[], 'independent':[], 'warnings':warnings}
        self.sec('IDENTIFICACIÓN Y ALCANCE')
        for k,l,v in [('cliente','Cliente / proyecto','Cliente Ejemplo SpA'),('ubic','Ubicación','S/E Ejemplo'),
                      ('serie','Equipo / número de serie',f'{code}-EJEMPLO'),('ensayista','Responsable','Ing. Ejemplo')]:
            self.kv(k,l,'',v)
        self.kv('fecha','Fecha de registro','fecha',datetime.date(2026,10,11),'yyyy-mm-dd')
        self.kv('norma_aplic','Normativa contractual aplicable','',names[0],dv=names)
        self.kv('fuente','Fuente del criterio / edición / contrato','', 'PENDIENTE: cargar norma oficial y contrato')
        self.kv('instrumento','Instrumento / serie / calibración','', 'Equipo ejemplo / SN001 / confirmar calibración')
    def kv(self,*args,**kwargs):
        r=super().kv(*args,**kwargs)
        if kwargs.get('note'):
            self.d.merge_cells(start_row=r,start_column=4,end_row=r,end_column=10)
            self.d.cell(r,4).alignment=WRAP
            self.d.row_dimensions[r].height=42
        return r
    def value(self,k):
        return self.ref(k)
    def calc(self):
        w=self.wb.create_sheet('Calculo'); title_bar(w,'CÁLCULO / ESTIMACIONES','Fórmulas sin macros; resultados sujetos al modelo y a los datos cargados.',13)
        return w
    def norm(self,*args,**kwargs):
        n=super().norm(*args,**kwargs)
        return n
    def _resumen(self):
        w=self.wb.create_sheet('Resumen'); title_bar(w,f'RESUMEN - {self.title}',None,8)
        w.merge_cells('A3:H3'); put(w,'A3','Evaluación preliminar. Los límites VERIFICAR requieren confirmación documental.','note')
        w.merge_cells('B4:H4'); put(w,'A4','Equipo','label'); put(w,'B4','='+self.ref('serie'),'link')
        heads=['Normativa / referencia','CUMPLE','NO CUMPLE','OBSERVAR','Sin dato','VERIFICAR','INFORMATIVO','RESULTADO']
        header(w,6,heads)
        for r,n in enumerate(self.norms,7):
            q=f"'{n.ws.title}'"; rg=f'{q}!I{n.first}:I{n.last}'
            put(w,f'A{r}',n.ws.title,'label')
            for col,word in [('B','CUMPLE'),('C','NO CUMPLE'),('D','OBSERVAR'),('G','INFORMATIVO')]:
                put(w,f'{col}{r}',f'=COUNTIF({rg},"{word}")','calc','0')
            put(w,f'E{r}',f'=COUNTBLANK({rg})','calc','0')
            put(w,f'F{r}',f'=COUNTIF({q}!L{n.first}:L{n.last},"VERIFICAR")','calc','0')
            put(w,f'H{r}',f'=IF(C{r}>0,"NO CUMPLE",IF(OR(D{r}>0,E{r}>0),"OBSERVAR",IF(B{r}>0,"CUMPLE","INFORMATIVO")))','calc',bold=True)
        last=6+len(self.norms); r=last+3
        put(w,f'A{r}','Veredicto contractual','label',bold=True); w.merge_cells(start_row=r,start_column=2,end_row=r,end_column=8)
        put(w,f'B{r}',f'=IFERROR(INDEX(H7:H{last},MATCH({self.ref("norma_aplic")},A7:A{last},0)),"OBSERVAR")','calc',bold=True)
        w.row_dimensions[r].height=30
        for rr,txt in enumerate(['Sin dato: falta una medición, referencia o límite requerido. No se considera aprobado.',
                'INFORMATIVO: estimación o comparación sin requisito normativo cargado.',
                'Seleccione el marco contractual en Datos. Cada hoja se evalúa de forma independiente.',
                'El ejemplo, los parámetros del modelo y los límites editables no sustituyen la norma oficial.'],r+2):
            w.merge_cells(start_row=rr,start_column=1,end_row=rr,end_column=8); put(w,f'A{rr}',txt,'note'); w[f'A{rr}'].alignment=WRAP; w.row_dimensions[rr].height=28
        self._cf_verdict(w,f'H7:H{last}'); self._cf_verdict(w,f'B{r}')
        for col,width in zip('ABCDEFGH',[40,13,13,13,13,13,15,21]): w.column_dimensions[col].width=width
        self.meta['summary_global']=f'Resumen!B{r}'
    def save(self,short):
        self._resumen(); self._instrucciones()
        # Corrige avisos genéricos de la biblioteca que atribuyen una adopción nacional no verificada.
        for row in self.inst:
            for c in row:
                if isinstance(c.value,str) and c.value.startswith("La hoja 'Chile'"):
                    c.value='Chile: referencia internacional heredada como ayuda técnica. Numeral nacional, aplicabilidad y protocolo deben confirmarse; no se afirma adopción automática.'
                if isinstance(c.value,str) and 'deben coincidir' in c.value: pass
        for n in self.norms: n.finish_cf()
        for w in self.wb:
            for rr in range(1,w.max_row+1):
                if w.cell(rr,1).value and w.cell(rr,1).fill.fgColor.rgb=='00D9E2F3' and all(w.cell(rr,cc).value is None for cc in range(2,w.max_column+1)):
                    w.merge_cells(start_row=rr,start_column=1,end_row=rr,end_column=w.max_column)
                    w.row_dimensions[rr].height=25
            w.sheet_view.showGridLines=False
            w.sheet_properties.tabColor={'Datos':'FFC000','Resumen':'00B050','Instrucciones':'7F7F7F'}.get(w.title,'2F5597')
            w.page_setup.orientation='landscape'; w.page_setup.paperSize=w.PAPERSIZE_A3
            w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0
            w.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
            w.print_options.horizontalCentered=True
            w.page_margins.left=.25; w.page_margins.right=.25; w.page_margins.top=.35; w.page_margins.bottom=.35
            if w.title in self.norm_names:
                for col,wd in zip('ABCDEFGHIJKLM',[5,28,12,13,14,13,13,13,18,29,24,15,31]): w.column_dimensions[col].width=wd
                for r in range(4, w.max_row+1):
                    if w.cell(r,12).value=='VERIFICAR': w.row_dimensions[r].height=80
                    elif w.cell(r,2).value and not w.cell(r,1).value:
                        w.merge_cells(start_row=r,start_column=2,end_row=r,end_column=3)
                        w.cell(r,2).alignment=WRAP
                        if w.cell(r,5).value:
                            w.merge_cells(start_row=r,start_column=5,end_row=r,end_column=13); w.cell(r,5).alignment=WRAP
                        w.row_dimensions[r].height=48
            elif w.title=='Datos':
                for col,wd in zip('ABCDEFGHIJ',[59,13,25,14,14,14,14,14,14,14]): w.column_dimensions[col].width=wd
                w.freeze_panes='D4'
            elif w.title=='Instrucciones':
                w['A1'].value=self.title; w.merge_cells('A1:C1'); w.row_dimensions[1].height=32
                w.merge_cells('A2:C2'); w.row_dimensions[2].height=28
                for r in range(4,w.max_row+1):
                    if w.cell(r,1).fill.fgColor.rgb!='00D9E2F3': w.row_dimensions[r].height=max(w.row_dimensions[r].height or 0,44)
            for row in w:
                for c in row:
                    if c.value is not None:
                        if c.row!=1: c.alignment=Alignment(vertical='center',wrap_text=True,horizontal=c.alignment.horizontal)
            if w.title!='Instrucciones' and w.cell(2,1).value:
                w.merge_cells(start_row=2,start_column=1,end_row=2,end_column=w.max_column); w.row_dimensions[2].height=28
            if w.title!='Instrucciones':
                w.merge_cells(start_row=1,start_column=1,end_row=1,end_column=w.max_column); w.row_dimensions[1].height=34
            w.print_area=f'A1:{L(w.max_column)}{w.max_row}' if not w.title.startswith('Grafico') else 'A1:L30'
            w.oddFooter.center.text=f'{self.code} - Ejemplo / criterios VERIFICAR - &P de &N'
        self.wb.calculation=CalcProperties(calcId=191029,fullCalcOnLoad=True,forceFullCalc=True)
        p=OUT/f'{self.code}_{short}.xlsx'; self.wb.save(p)
        self.meta['file']=str(p)
        (TMP/f'{self.code}_meta.json').write_text(json.dumps(self.meta,ensure_ascii=False,indent=2),encoding='utf-8')
        return p

def header(w,r,heads):
    for c,h in enumerate(heads,1):
        cell=w.cell(r,c,h); cell.font=F_HDR; cell.fill=FILL_HDR; cell.alignment=CENTER; cell.border=BORDER
    w.row_dimensions[r].height=44
    w.freeze_panes=f'C{r+1}'

def table(w,r,heads,rows):
    header(w,r,heads)
    for rr,vals in enumerate(rows,r+1):
        for c,v in enumerate(vals,1): put(w,f'{L(c)}{rr}',v,'in','0.000' if isinstance(v,(int,float)) else None)
        w.row_dimensions[rr].height=30
    return r+1

def link(expr):
    return f'=IF({expr}="","",{expr})'

def check(n,label,meas,kind='upper',limit=None,ref=None,note='',cl=None):
    cl=cl or f'{n.ws.title}: edición y numeral/tabla por confirmar'
    r=n.check(label,'Equipo',link(meas),link(ref) if ref else None,'info' if kind=='info' else 'rng',
            None if kind!='lower' else link(limit), link(limit) if kind=='upper' else None,
            'Información / comparación' if kind=='info' else 'Criterio editable; confirmar aplicabilidad y valor',cl,'VERIFICAR',note)
    if kind!='info':
        cmp=f'D{r}<=H{r}' if kind=='upper' else f'D{r}>=G{r}'
        lim=f'H{r}' if kind=='upper' else f'G{r}'
        n.ws[f'I{r}']=f'=IF(OR(NOT(ISNUMBER(D{r})),NOT(ISNUMBER({lim}))),"",IF({cmp},"CUMPLE","NO CUMPLE"))'
    else: n.ws[f'I{r}']=f'=IF(D{r}="","","INFORMATIVO")'
    return f'{n.ws.title}!I{r}'

def add_test(b,name,changes,expect):
    b.meta['tests'].append({'name':name,'changes':changes,'expect':expect})

def add_independent(b,cell,value): b.meta['independent'].append({'cell':cell,'expected':value})

def refaddr(ref): return ref.replace('$','')

def recalc(source,dest):
    dest.mkdir(parents=True,exist_ok=True)
    profile=TMP/'lo_profile'
    cmd=[str(LO),f'-env:UserInstallation={profile.as_uri()}','--headless','--convert-to','xlsx','--outdir',str(dest),str(source)]
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=120)
    except subprocess.TimeoutExpired:
        # LibreOffice se ejecuta con un perfil propio; terminar solamente el árbol iniciado se maneja con taskkill si fuese necesario.
        raise RuntimeError('LibreOffice excedió 120 s; detener y revisar el perfil aislado J01')
    target=dest/source.name
    if r.returncode or not target.exists(): raise RuntimeError(r.stdout+'\n'+r.stderr)
    return target

def cellval(wb,cell):
    s,a=cell.split('!'); return wb[s.strip("'")][a.replace('$','')].value

def validate(code):
    meta=json.loads((TMP/f'{code}_meta.json').read_text(encoding='utf-8')); original=ROOT/meta['file']
    def features(w):
        # LO puede unir reglas equivalentes en un rango discontinuo. Comparar celdas cubiertas × reglas.
        cf=sum(sum((rg.max_row-rg.min_row+1)*(rg.max_col-rg.min_col+1) for rg in k.sqref.ranges)*len(v) for k,v in w.conditional_formatting._cf_rules.items())
        return len(w.data_validations.dataValidation),cf,len(w._charts)
    raw=load_workbook(original); initial_features={w.title:features(w) for w in raw}
    cache=recalc(original,TMP/code/'recalc'); wb=load_workbook(cache,data_only=True); fw=load_workbook(cache)
    errors=[f'{w.title}!{c.coordinate}={c.value}' for w in wb for row in w for c in row if c.data_type=='e']
    assert not errors,errors
    formulas=[c.value for w in fw for row in w for c in row if c.data_type=='f']
    assert formulas and all(not any(t in f.upper() for t in ['XLOOKUP(','XMATCH(','LET(','LAMBDA(','FILTER(','SORT(','UNIQUE(','SEQUENCE(','[']) for f in formulas)
    for w in fw:
        assert initial_features[w.title]==features(w),(w.title,'lost features',initial_features[w.title],features(w))
    for item in meta['independent']:
        v=cellval(wb,item['cell']); e=item['expected']
        assert isinstance(v,(int,float)) and abs(v-e)<=1e-6*max(abs(e),1e-10),(item,v)
    log=[]
    for i,t in enumerate(meta['tests']):
        copy=load_workbook(original)
        for addr,v in t['changes'].items():
            s,a=addr.split('!'); copy[s][a.replace('$','')]=v
        p=TMP/code/'cases'/f'{i:02d}.xlsx'; p.parent.mkdir(parents=True,exist_ok=True); copy.save(p)
        q=recalc(p,p.parent/'recalc'); testwb=load_workbook(q,data_only=True)
        errs=[(w.title,c.coordinate,c.value) for w in testwb for row in w for c in row if c.data_type=='e']; assert not errs,(t['name'],errs)
        for addr,expected in t['expect'].items():
            actual=cellval(testwb,addr)
            if isinstance(expected,(int,float)):
                assert abs(actual-expected)<=1e-6*max(abs(expected),1e-10),(t['name'],addr,actual,expected)
            elif expected=='': assert actual in ('',None),(t['name'],addr,actual)
            else: assert actual==expected,(t['name'],addr,actual,expected)
        log.append(t['name']+' → OK')
    shutil.copy2(cache,original)
    # El PDF se produce a partir del libro final. Los PNG por hoja conservan escala legible A3.
    pd=TMP/code/'visual'; pd.mkdir(parents=True,exist_ok=True)
    cmd=[str(LO),f'-env:UserInstallation={(TMP/"lo_profile").as_uri()}','--headless','--convert-to','pdf','--outdir',str(pd),str(original)]
    r=subprocess.run(cmd,capture_output=True,timeout=120); assert r.returncode==0
    pdf=pd/(original.stem+'.pdf'); assert pdf.exists()
    render_result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'02_trabajo/TR/render_pdf_j01.ps1'),'-PdfPath',str(pdf),'-OutputDir',str(pd)],check=True,capture_output=True,timeout=120)
    from PIL import Image,ImageDraw
    count=int(re.search(rb'Renderizadas (\d+)',render_result.stdout).group(1))
    pages=sorted(pd.glob('pagina-*.png'))[:count]; tiles=[]
    for page in pages:
        im=Image.open(page).convert('RGB'); im.thumbnail((760,540)); tile=Image.new('RGB',(780,565),'#dddddd'); tile.paste(im,(10,20)); ImageDraw.Draw(tile).text((10,3),page.stem,fill='black'); tiles.append(tile)
    canvas=Image.new('RGB',(780*3,565*math.ceil(len(tiles)/3)),'white')
    for i,tile in enumerate(tiles): canvas.paste(tile,((i%3)*780,(i//3)*565))
    canvas.save(pd/'contacto.png')
    result={'id':code,'archivo':meta['file'],'formulas':len(formulas),'errores':len(errors),'contrastes':len(meta['independent']),
            'pruebas':log,'verificar':sum(c.value=='VERIFICAR' for w in fw for row in w for c in row if c.column==12),
            'features':initial_features,'reservas':meta['warnings'],'visual':'PENDIENTE inspección de PNG','estado':'PENDIENTE QA visual'}
    (TMP/code/'resultado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

def register(code):
    p=TMP/code/'resultado.json'; result=json.loads(p.read_text(encoding='utf-8'))
    result['visual']='PDF de todas las hojas y PNG inspeccionados. Texto y gráfico legibles.'; result['estado']='OK con reservas'
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    records=[]
    for pp in sorted(TMP.glob('TR-*/resultado.json')):
        d=json.loads(pp.read_text(encoding='utf-8'))
        if d['estado']=='OK con reservas':
            book=load_workbook(ROOT/d['archivo'],data_only=True)
            d['verificar']=sum(c.value=='VERIFICAR' for w in book for row in w for c in row if c.column==12)
            pp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
            records.append(d)
    text='# QA J01 — AREA TR\n\nTrabajo secuencial, sin delegación. Temporales en `02_trabajo/TR/_pruebas/J01/`, debido a la restricción de escritura dentro del proyecto. Biblioteca y 16 libros existentes sin modificar.\n\n'
    text+='Generación local con openpyxl según el constructor exigido. Node/artifact-tool no está disponible en PATH; recálculo real LibreOffice con perfil aislado dentro de esta carpeta, timeout 120 s. Contrastes independientes Python, tolerancia relativa 1e-6. PDF de todas las hojas y PNG conservados junto con metadatos, casos y resultados JSON.\n\n'
    text+='| ID | Archivo / estado | Fórmulas | Errores | Pruebas negativas, borde y recuperación | VERIFICAR | Supuestos / reservas / desviaciones / norma pendiente |\n|---|---|---:|---:|---|---:|---|\n'
    for d in records:
        text+=f'| {d["id"]} | `{d["archivo"]}` — {d["estado"]} | {d["formulas"]} | {d["errores"]} | '+ '; '.join(d['pruebas'])+f'; {d["contrastes"]} contrastes independientes; DV/CF/gráficos preservados | {d["verificar"]} | '+'; '.join(d['reservas']).replace('|','/')+' |\n'
    text+='\n## Dudas abiertas (máximo 15 líneas)\n\n'
    for txt in ['Confirmar ediciones contractuales y numerales IEC/IEEE y el requisito chileno aplicable.',
                'TR-17: obtener parámetros térmicos del fabricante, régimen de carga, aislamiento y límites; validar el modelo simplificado y subdividir los pasos.',
                'TR-18: obtener criterio de variación de reactancia por categoría/diseño; método del factor de asimetría y evidencias del ensayo.',
                'TR-19: definir tecnología OIP/RIP/RIS, tensión/frecuencia de ensayo y límites C1/C2/tan δ del fabricante.',
                'TR-20: cargar curvas de equilibrio validadas para aceite/papel y demostrar equilibrio; evaluar burbujas con estudio específico.',
                'TR-21: confirmar correlaciones, unidades, historial de aceite, papel y DP medido; no convertir una estimación en vida remanente exacta.',
                'TR-22: incorporar manual OLTC, valores de fábrica y campañas comparables; no existe un veredicto normativo numérico propio en este libro.',
                'TR-23: cargar protocolo SEC vigente y tablas de eficiencia/pérdidas máximas; completar certificados de rutina y ruido.']:
        text+='- '+txt+'\n'
    (ROOT/'04_notas/QA_J01.md').write_text(text,encoding='utf-8')
    print(code+' registrado QA; '+str(len(records))+' plantilla(s) terminada(s).')

if __name__=='__main__':
    if sys.argv[1]=='validate': validate(sys.argv[2])
    elif sys.argv[1]=='register': register(sys.argv[2])
