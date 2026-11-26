import unittest,sys,subprocess,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from nucleo import catalog,resolve,inspect,libreoffice,audit
import tempfile; TMP=Path(tempfile.gettempdir())/'ensayos-electricos-tests'; TMP.mkdir(parents=True,exist_ok=True)
def run(script,*args):
 return subprocess.run([sys.executable,str(ROOT/'scripts'/script),*map(str,args)],capture_output=True,text=True,encoding='utf-8')
class Nucleo(unittest.TestCase):
 def test_catalogo(self):
  r=run('catalogo.py','construir'); self.assertEqual(r.returncode,0,r.stderr); self.assertEqual(len(catalog()),106)
 def test_buscar(self):
  r=run('catalogo.py','buscar','cortocircuito','--area','TR','--json'); self.assertIn('TR-18',[b['id'] for b in json.loads(r.stdout)])
 def test_flujos(self):
  for id in ['TB-01','TR-18','PT-02','SP-01']:
   with self.subTest(id=id):
    source=resolve(id); before=hashlib.sha256(source.read_bytes()).hexdigest()
    for ext in ['json','csv']:
     values=TMP/(id+'.'+ext); out=TMP/(id+'_'+ext+'.xlsx')
     r=run('campos.py',id,'--salida',values); self.assertEqual(r.returncode,0,r.stderr)
     r=run('llenar.py',id,'--valores',values,'--salida',out); self.assertEqual(r.returncode,0,r.stderr)
     self.assertTrue(out.with_suffix('.registro.json').exists())
     r=run('recalcular.py',out)
     if libreoffice(): self.assertEqual(r.returncode,0,r.stderr)
     else: self.assertEqual(r.returncode,2)
     r=run('veredicto.py',out,'--json'); self.assertIn(r.returncode,[0,1],r.stderr); data=json.loads(r.stdout)
     if libreoffice(): self.assertFalse(data['cache_faltante'])
     self.assertTrue(data['normativas'])
    self.assertEqual(before,hashlib.sha256(source.read_bytes()).hexdigest())
 def test_formula_rechazada(self):
  from openpyxl import load_workbook
  w=load_workbook(resolve('TB-01')); key=next(s.title+'!'+c.coordinate for s in w for row in s for c in row if c.data_type=='f'); w.close()
  f=TMP/'negativa.json'; f.write_text(json.dumps({key:123}),encoding='utf-8'); out=TMP/'negativa.xlsx'
  r=run('llenar.py','TB-01','--valores',f,'--salida',out); self.assertEqual(r.returncode,2); self.assertFalse(out.exists())
 def test_auditoria_106(self):
  files=list((ROOT/'plantillas').rglob('*.xlsx')); self.assertEqual(len(files),106)
  results=[audit(p) for p in files]; (TMP/'auditoria.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
  # Hallazgos heredados se informan: el control no altera originales.
  self.assertEqual(len(results),106)
  self.assertFalse([f for b in results for f in b['hallazgos'] if f['tipo'] in ('error_cache','funcion_prohibida','vinculo_externo','vinculos_externos')])
if __name__=='__main__': unittest.main(verbosity=2)
