"""Núcleo común; no evalúa fórmulas ni inventa criterios."""
from pathlib import Path
import argparse,csv,json,re,sys,unicodedata,datetime,collections,shutil,subprocess,tempfile,os,zipfile,xml.etree.ElementTree as ET
from openpyxl import load_workbook
if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr,"reconfigure"): sys.stderr.reconfigure(encoding="utf-8")
ROOT=Path(__file__).resolve().parents[1]
TEMP_ROOT=Path(os.environ.get('ENSAYOS_TEMP') or Path(tempfile.gettempdir())/'ensayos-electricos')
TEMP_ROOT.mkdir(parents=True,exist_ok=True)
tempfile.tempdir=str(TEMP_ROOT)
def dump(x): return json.dumps(x,ensure_ascii=False,indent=2,default=str)
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',str(s)).lower() if unicodedata.category(c)!='Mn')
def color(c): return c.rgb[-6:].upper() if c is not None and c.type=='rgb' else ''
def catalog(): return json.loads((ROOT/'data/catalogo.json').read_text(encoding='utf-8'))
def resolve(s):
 p=Path(s)
 if p.suffix.lower()=='.xlsx' and p.is_file(): return p.resolve()
 for b in catalog():
  if b['id'].upper()==s.upper(): return ROOT/b['archivo']
 raise ValueError('ID o archivo desconocido: '+s)
def inspect(p):
 w=load_workbook(p); cached=load_workbook(p,data_only=True); fields=[]; checks=[]; norms=[]; selector=None
 for s in w:
  if s.title=='Instrucciones': continue
  for row in s:
   for c in row:
    if c.data_type!='f' and color(c.font.color)=='0000FF' and color(c.fill.fgColor) in ('FFF2CC','DDEBF7'):
     left=[s.cell(c.row,j).value for j in range(1,c.column) if s.cell(c.row,j).value is not None and s.cell(c.row,j).data_type!='f']
     label=str(left[0]) if left else ''
     if not label:
      for r in range(c.row-1,2,-1):
       v=s.cell(r,c.column).value
       if isinstance(v,str) and not v.startswith('='): label=v; break
     fields.append(dict(hoja=s.title,celda=c.coordinate,etiqueta=label,unidad=str(left[-1]) if len(left)>1 else '',valor_ejemplo=c.value))
     if 'normativa contractual aplicable' in fold(label):
      opts=[]
      for dv in s.data_validations.dataValidation:
       if c.coordinate in dv.sqref:
        f=dv.formula1 or ''
        if f.startswith('"'): opts=f.strip('"').split(',')
        else:
         try:
          sn,rg=f.lstrip('=').split('!'); opts=[v.value for rr in w[sn.strip("'")][rg.replace('$','')] for v in rr if v.value is not None]
         except (KeyError,ValueError): pass
      selector=dict(hoja=s.title,celda=c.coordinate,opciones=opts)
  # Las hojas normativas del proyecto tienen RESULTADO en I y estado en L.
  for row in s:
   c=s.cell(row[0].row,9); r=c.row
   if (s.cell(r,12).value in ('VERIFICAR','CONTRASTADO') or (s.cell(r,12).data_type=='f' and 'VERIFICAR' in s.cell(r,12).value)) and s.cell(r,9).data_type=='f':
    if s.title not in norms: norms.append(s.title)
    checks.append(dict(hoja=s.title,fila=r,descripcion=cached[s.title].cell(r,2).value or s.cell(r,2).value,clausula=cached[s.title].cell(r,11).value or s.cell(r,11).value,criterio=cached[s.title].cell(r,10).value or s.cell(r,10).value,celda_resultado=c.coordinate,estado_verificacion='VERIFICAR' if s.cell(r,12).data_type=='f' else s.cell(r,12).value))
 name=p.stem; ident='TB-'+name[:2] if p.parent.name=='TR_base' else name.split('_')[0]
 qa=[]; reserves=[]
 for f in sorted((ROOT/'references/qa').glob('*.md')):
  lines=[line for line in f.read_text(encoding='utf-8').splitlines() if re.search(r'\b'+re.escape(ident)+r'\b',line)]
  if lines: qa.append(f.relative_to(ROOT).as_posix()); reserves.extend(lines)
 title=w['Instrucciones']['A1'].value if 'Instrucciones' in w.sheetnames else name
 out=dict(id=ident,titulo=title or name,area='TR' if ident.startswith('TB-') else p.parent.name,archivo=p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p),hojas=w.sheetnames,hojas_normativa=norms,selector_normativa=selector,campos_entrada=fields,verificaciones=checks,tipo='evaluacion' if checks else 'calculo',reservas='Consultar QA: criterios VERIFICAR pendientes de norma oficial.' if not reserves else ' '.join(line.split('|')[-3].strip() if line.startswith('|') and len(line.split('|'))>4 else line for line in reserves)[-700:],qa_ref=qa or ['references/estado_verificacion.md'])
 # Informativa solo cuando el texto declara explícitamente ese alcance.
 if 'informativo' in fold(title) or 'informativa' in fold(title): out['tipo']='informativa'
 w.close(); cached.close(); return out

def caches(p):
 """Distingue fórmula con cadena vacía recalculada de caché no escrita."""
 missing=[]
 with zipfile.ZipFile(p) as z:
  ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
  for n in z.namelist():
   if re.match(r'xl/worksheets/sheet\d+.xml$',n):
    for c in ET.fromstring(z.read(n)).findall('.//m:c',ns):
     if c.find('m:f',ns) is not None:
      v=c.find('m:v',ns)
      if v is None or (v.text is None and c.get('t') not in ('str','inlineStr')): missing.append(n+':'+c.get('r'))
 return missing

def verdict(p):
 info=inspect(p); w=load_workbook(p,data_only=True); per={}; bad=[]; verify=[]
 for v in info['verificaciones']:
  val=w[v['hoja']][v['celda_resultado']].value
  cnt=per.setdefault(v['hoja'],dict(conteos={},veredicto=None)); k=str(val) if val not in (None,'') else 'SIN DATO'; cnt['conteos'][k]=cnt['conteos'].get(k,0)+1
  if val in ('NO CUMPLE','OBSERVAR'): bad.append(dict(v,resultado=val))
  if v['estado_verificacion']=='VERIFICAR': verify.append(v)
 summary=[]; globalv=None
 if 'Resumen' in w.sheetnames:
  for row in w['Resumen']:
   vs=[c.value for c in row]
   if any(v is not None for v in vs): summary.append(vs)
   for c in row:
    if isinstance(c.value,str) and 'veredicto global' in fold(c.value): globalv=w['Resumen'].cell(c.row,c.column+1).value
   if vs and vs[0] in per:
    for v in reversed(vs[1:]):
     if isinstance(v,str) and any(x in v for x in ('CUMPLE','OBSERVAR','INFORMATIVO','SIN DATOS')): per[vs[0]]['veredicto']=v; break
 sel=info['selector_normativa']; chosen=w[sel['hoja']][sel['celda']].value if sel else None
 if globalv is None and chosen in per: globalv=per[chosen]['veredicto']
 missing=caches(p)
 out=dict(archivo=str(p),normativa_elegida=chosen,global_=globalv,veredicto_global=globalv,normativas=per,filas=bad,criterios_VERIFICAR=verify,resumen=summary,cache_faltante=missing,advertencias=['Libro sin recalcular o caché incompleta; no emitir conclusión.'] if missing else [])
 w.close(); return out

def audit(p):
 w=load_workbook(p); v=load_workbook(p,data_only=True); findings=[]
 forbidden='XLOOKUP XMATCH LET LAMBDA FILTER UNIQUE SORT SORTBY SEQUENCE RANDARRAY TEXTJOIN IFS SWITCH MAXIFS MINIFS CONCAT'.split()
 for s in w:
  for row in s:
   for c in row:
    cv=v[s.title][c.coordinate]
    kind=[]
    if cv.data_type=='e': kind.append('error_cache')
    if c.data_type=='f':
     f=re.sub(r'"(?:[^"]|"")*"','',c.value).upper()
     if any(re.search(r'(?<![A-Z0-9_])'+x+r'\s*\(',f) for x in forbidden): kind.append('funcion_prohibida')
     if re.search(r'\[[^]]+\].*!',f): kind.append('vinculo_externo')
    for k in kind: findings.append(dict(tipo=k,hoja=s.title,celda=c.coordinate,valor=cv.value))
 if w._external_links: findings.append(dict(tipo='vinculos_externos',cantidad=len(w._external_links)))
 for item in inspect(p)['verificaciones']:
  s=v[item['hoja']]; r=item['fila']; result=s[item['celda_resultado']].value
  formula=w[item['hoja']][item['celda_resultado']].value or ''
  used=[col for col in ('G','H') if re.search(r'\$?'+col+r'\$?'+str(r)+r'(?!\d)',str(formula))]
  if result=='NO CUMPLE' and any(s[f'{col}{r}'].value in (None,'') for col in used): findings.append(dict(tipo='posible_falso_no_cumple_limite_vacio',**item))
  if s[f'D{r}'].value in (None,'') and result not in ('OBSERVAR',None,'','—'): findings.append(dict(tipo='medicion_ausente_sin_observar',**item))
 missing=caches(p)
 if missing: findings.append(dict(tipo='formulas_sin_cache',cantidad=len(missing),celdas=missing))
 w.close(); v.close(); return dict(archivo=str(p),hallazgos=findings)

def libreoffice():
 for n in ('soffice','libreoffice','scalc'):
  if shutil.which(n): return shutil.which(n)
 for base in (os.environ.get('ProgramFiles','C:/Program Files'),os.environ.get('ProgramFiles(x86)','C:/Program Files (x86)')):
  p=Path(base)/'LibreOffice/program/soffice.exe'
  if p.exists(): return str(p.with_suffix('.com') if p.with_suffix('.com').exists() else p)
 return None


def _md(v): return str('' if v is None else v).replace('|','\\|').replace('\n',' ')
def render_md(out,p):
 L=['# Borrador de informe técnico','',f'- **Archivo:** {p.name}',f"- **Normativa contractual (selector en Datos):** {_md(out['normativa_elegida'])}",f"- **Veredicto global:** **{_md(out['global_'])}**",f"- **Fecha de emisión del borrador:** {datetime.date.today().isoformat()}",'']
 if out['cache_faltante']: L+=['> **Atención:** hay fórmulas sin valor calculado. Recalcule (recalcular.py o abrir y guardar en Excel) antes de usar este veredicto.','']
 for a in out['advertencias']: L.append(f'> {_md(a)}')
 L+=['','## Resultados por normativa','']
 cats=['CUMPLE','NO CUMPLE','OBSERVAR','INFORMATIVO']
 L+=['| Normativa | Veredicto | '+' | '.join(cats)+' |','|'+'---|'*(len(cats)+2)]
 for n,d in out['normativas'].items():
  c=d.get('conteos',{}); L.append(f"| {_md(n)} | {_md(d.get('veredicto'))} | "+' | '.join(str(c.get(k,0)) for k in cats)+' |')
 L+=['','## Hallazgos (NO CUMPLE / OBSERVAR)','']
 if out['filas']:
  L+=['| Normativa | Fila | Verificación | Resultado | Criterio | Cláusula | Estado |','|---|---|---|---|---|---|---|']
  for f in out['filas']: L.append(f"| {_md(f.get('hoja'))} | {_md(f.get('fila'))} | {_md(f.get('descripcion'))} | **{_md(f.get('resultado'))}** | {_md(f.get('criterio'))} | {_md(f.get('clausula'))} | {_md(f.get('estado_verificacion'))} |")
  L+=['','Antes de atribuir un NO CUMPLE al equipo, descartar errores de unidades, mapeo de celdas, toma o temperatura de referencia.']
 else: L.append('Sin hallazgos.')
 crit=collections.OrderedDict()
 for f in out['criterios_VERIFICAR']:
  k=(f.get('descripcion'),f.get('clausula')); crit[k]=crit.get(k,0)+1
 L+=['',f'## Criterios en estado VERIFICAR ({len(crit)} distintos)','','Límites cargados de conocimiento técnico general; confirmar con la norma oficial o la especificación del mandante antes de firmar.','','| Verificación | Cláusula | Filas |','|---|---|---|']
 L+=[f'| {_md(a)} | {_md(b)} | {n} |' for (a,b),n in crit.items()]
 L+=['','## Supuestos y pendientes','','- (Completar: datos de placa supuestos, condiciones de ensayo, instrumento, valores de fábrica usados.)','- Este borrador no certifica el equipo; requiere revisión y firma del ingeniero responsable.']
 return '\n'.join(L)

def main(tool):
 a=argparse.ArgumentParser(description='Ensayos eléctricos: '+tool)
 if tool=='catalogo':
  sub=a.add_subparsers(dest='op',required=True)
  sub.add_parser('construir'); b=sub.add_parser('buscar'); b.add_argument('texto'); b.add_argument('--area'); b.add_argument('--json',action='store_true'); b=sub.add_parser('mostrar'); b.add_argument('id'); b.add_argument('--json',action='store_true'); b.add_argument('--completo',action='store_true',help='ficha completa (puede pesar >100 KB)')
 else:
  a.add_argument('libro')
  if tool in ('campos','llenar','recalcular'): a.add_argument('--salida',required=tool!='recalcular')
  if tool=='llenar': a.add_argument('--valores',required=True); a.add_argument('--normativa')
  if tool in ('auditar','veredicto'):
   g=a.add_mutually_exclusive_group(); g.add_argument('--json',action='store_true')
   if tool=='veredicto': g.add_argument('--md',action='store_true')
 args=a.parse_args()
 try:
  if tool=='catalogo':
   if args.op=='construir':
    books=[inspect(p) for p in sorted((ROOT/'plantillas').rglob('*.xlsx'))]; (ROOT/'data').mkdir(exist_ok=True); (ROOT/'data/catalogo.json').write_text(dump(books),encoding='utf-8'); print(len(books)); return 0
   books=catalog()
   if args.op=='mostrar':
    matches=[b for b in books if b['id'].upper()==args.id.upper()]
    if not matches: raise ValueError('ID desconocido')
    b=matches[0]
    if args.completo: print(dump(b)); return 0
    crit=collections.OrderedDict()
    for v in b['verificaciones']:
     k=(v.get('hoja'),v.get('descripcion'))
     if k not in crit: crit[k]=dict(hoja=v.get('hoja'),descripcion=v.get('descripcion'),clausula=v.get('clausula'),criterio=v.get('criterio'),estado=v.get('estado_verificacion'),filas=0)
     crit[k]['filas']+=1
    est=collections.Counter(c['estado'] for c in crit.values())
    print(dump(dict(id=b['id'],titulo=b['titulo'],area=b['area'],archivo=b['archivo'],tipo=b['tipo'],hojas=b['hojas'],hojas_normativa=b['hojas_normativa'],selector_normativa=b['selector_normativa'],
      n_campos_entrada=len(b['campos_entrada']),campos_datos=[c for c in b['campos_entrada'] if c.get('hoja')=='Datos'][:60],
      criterios_unicos=list(crit.values()),estados=dict(est),reservas=b['reservas'],qa_ref=b['qa_ref'],
      nota='Resumen. Campos completos: campos.py <ID> --salida x.csv. Ficha completa: mostrar <ID> --completo.')))
    return 0
   toks=[t for t in re.split(r'[^0-9a-z\-]+',fold(args.texto)) if len(t)>2 or t.isdigit() or re.match(r'^[a-z]{2}-?\d',t)]
   scored=[]
   for b in books:
    if args.area and b['area'].upper()!=args.area.upper(): continue
    tit=fold(b['id']+' '+b['titulo']); rest=fold(dump([b['hojas_normativa'],b['verificaciones']]))
    if toks and all(t in tit or t in rest for t in toks):
     scored.append((-sum(3 if t in tit else 1 for t in toks),b['id'],b))
   matches=[x[2] for x in sorted(scored,key=lambda x:(x[0],x[1]))]
   print(dump([dict(id=b['id'],titulo=b['titulo'],area=b['area'],normativas=b['hojas_normativa'],archivo=b['archivo']) for b in matches])); return 0
  if tool=='auditar':
   p=Path(args.libro); paths=sorted(p.rglob('*.xlsx')) if p.is_dir() else [resolve(args.libro)]
   out=[audit(p) for p in paths]; print(dump(out)); return int(any(x['hallazgos'] for x in out))
  p=resolve(args.libro)
  if tool=='recalcular':
   lo=libreoffice()
   if not lo: raise ValueError('LibreOffice no disponible. Excel recalcula al abrir; guardar antes de leer veredicto.')
   dst=Path(args.salida).resolve() if args.salida else p
   if dst.is_relative_to(ROOT/'plantillas'): raise ValueError('Recálculo sobre plantillas/ prohibido; use --salida')
   dst.parent.mkdir(parents=True,exist_ok=True)
   tempbase=TEMP_ROOT
   with tempfile.TemporaryDirectory(dir=tempbase,prefix='lo_') as temp:
    td=Path(temp); src=td/'entrada'; src.mkdir(); shutil.copy2(p,src/'libro.xlsx'); out=td/'salida'; out.mkdir()
    r=subprocess.run([lo,'-env:UserInstallation='+(td/'perfil').as_uri(),'--headless','--norestore','--nodefault','--nofirststartwizard','--convert-to','xlsx','--outdir',str(out),str(src/'libro.xlsx')],capture_output=True,text=True,timeout=180,env=dict(os.environ,TEMP=str(td),TMP=str(td)))
    if r.returncode or not (out/'libro.xlsx').exists(): raise ValueError('Recálculo falló: '+r.stdout+r.stderr)
    shutil.copy2(out/'libro.xlsx',dst)
   print(str(dst)); return 0
  if tool=='veredicto':
   out=verdict(p)
   if args.md:
    print(render_md(out,p))
   else: print(dump(out))
   return int(bool(out['cache_faltante'] or out['filas'] or out['criterios_VERIFICAR'] or out['global_'] in (None,'OBSERVAR','NO CUMPLE')))
  info=inspect(p); fields=info['campos_entrada']; dst=Path(args.salida).resolve(); dst.parent.mkdir(parents=True,exist_ok=True)
  if tool=='campos':
   rows=[dict(hoja=f['hoja'],celda=f['celda'],etiqueta=f['etiqueta'],unidad=f['unidad'],valor_actual=f['valor_ejemplo']) for f in fields]
   if dst.suffix.lower()=='.json': dst.write_text(dump(rows),encoding='utf-8')
   elif dst.suffix.lower()=='.csv':
    with dst.open('w',encoding='utf-8-sig',newline='') as stream:
     wr=csv.DictWriter(stream,fieldnames=['hoja','celda','etiqueta','unidad','valor_actual']); wr.writeheader(); wr.writerows(rows)
   else: raise ValueError('Salida debe ser CSV o JSON')
   return 0
  if dst==p or dst.is_relative_to(ROOT/'plantillas') or dst.suffix.lower()!='.xlsx': raise ValueError('Salida debe ser una copia .xlsx fuera de plantillas/')
  vp=Path(args.valores)
  if vp.suffix.lower()=='.json': values=json.loads(vp.read_text(encoding='utf-8-sig'))
  elif vp.suffix.lower()=='.csv':
   with vp.open(encoding='utf-8-sig',newline='') as stream: values=list(csv.DictReader(stream))
  else: raise ValueError('Valores debe ser CSV o JSON')
  if isinstance(values,dict): values=[dict(clave=k,valor_actual=v) for k,v in values.items()]
  w=load_workbook(p); changes=[]
  for row in values:
   key=row.get('clave') or (row['hoja']+'!'+row['celda'] if row.get('hoja') and row.get('celda') else row.get('etiqueta'))
   candidates=[f for f in fields if key==f['hoja']+'!'+f['celda'] or key==f['etiqueta']]
   if len(candidates)!=1: raise ValueError('Celda no registrada, fórmula o etiqueta ambigua: '+str(key))
   f=candidates[0]; c=w[f['hoja']][f['celda']]; value=row.get('valor_actual',row.get('valor'))
   if c.data_type=='f' or (isinstance(value,str) and value.startswith(('=','+','@'))): raise ValueError('No se permite escribir fórmulas: '+str(key))
   if vp.suffix.lower()=='.csv':
    if value=='': value=None
    elif isinstance(f['valor_ejemplo'],(int,float)):
     try: value=float(value)
     except ValueError: raise ValueError('Valor numérico inválido: '+str(key))
    elif isinstance(f['valor_ejemplo'],datetime.datetime): value=datetime.datetime.fromisoformat(value)
   if vp.suffix.lower()=='.json' and isinstance(f['valor_ejemplo'],datetime.datetime) and isinstance(value,str): value=datetime.datetime.fromisoformat(value)
   changes.append(dict(hoja=f['hoja'],celda=f['celda'],antes=c.value,despues=value)); c.value=value
  if args.normativa:
   sel=info['selector_normativa']
   if not sel or args.normativa not in sel['opciones']: raise ValueError('Normativa fuera de opciones')
   c=w[sel['hoja']][sel['celda']]; changes.append(dict(hoja=sel['hoja'],celda=sel['celda'],antes=c.value,despues=args.normativa)); c.value=args.normativa
  w.save(dst); w.close(); dst.with_suffix('.registro.json').write_text(dump(dict(origen=str(p),salida=str(dst),fecha=datetime.datetime.now().isoformat(),cambios=changes,requiere_recalculo=True)),encoding='utf-8'); print(str(dst)); return 0
 except (ValueError,KeyError,OSError,TypeError,subprocess.TimeoutExpired,zipfile.BadZipFile) as e:
  print('Error: '+str(e),file=sys.stderr); return 2
