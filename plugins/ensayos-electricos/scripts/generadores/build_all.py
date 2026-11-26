"""Generación local: 16 base y dos ejemplos; recálculo separado."""
from pathlib import Path
import argparse,os,sys,importlib.util,tempfile
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/lib'))
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--salida',required=True); p.add_argument('--sobrescribir',action='store_true')
 p.add_argument('--ejemplo',choices=['gen_TR-18','gen_SP-01','base','todos'],default='todos')
 a=p.parse_args(argv); dest=Path(a.salida).resolve()
 if dest.is_relative_to(ROOT/'plantillas') and not a.sobrescribir: p.error('plantillas/ requiere --sobrescribir')
 if dest.exists() and list(dest.glob('*.xlsx')) and not a.sobrescribir: p.error('Destino con libros existentes: use --sobrescribir')
 dest.mkdir(parents=True,exist_ok=True); temp=Path(os.environ.get('ENSAYOS_TEMP') or Path(tempfile.gettempdir())/'ensayos-electricos'); temp.mkdir(parents=True,exist_ok=True); tempfile.tempdir=str(temp); os.environ['ENSAYOS_SALIDA']=str(dest)
 if a.ejemplo in ('base','todos'):
  import tests_a,tests_b,tests_c,tests_d,tests_e
  names = {
   "t01": ("01_Relacion_de_Transformacion_y_Grupo.xlsx", tests_a.t01),
   "t02": ("02_Resistencia_de_Devanados.xlsx", tests_a.t02),
   "t03": ("03_Perdidas_y_Corriente_en_Vacio.xlsx", tests_a.t03),
   "t04": ("04_Impedancia_y_Perdidas_en_Carga.xlsx", tests_b.t04),
   "t05": ("05_Resistencia_de_Aislacion_IR_PI.xlsx", tests_b.t05),
   "t06": ("06_Factor_de_Potencia_tan_delta_Capacitancia.xlsx", tests_c.t06),
   "t07": ("07_Tension_Aplicada_e_Inducida.xlsx", tests_c.t07),
   "t08": ("08_Impulso_Atmosferico.xlsx", tests_c.t08),
   "t09": ("09_Descargas_Parciales.xlsx", tests_c.t09),
   "t10": ("10_Calentamiento.xlsx", tests_d.t10),
   "t11": ("11_Nivel_de_Ruido.xlsx", tests_d.t11),
   "t12": ("12_FRA_Respuesta_en_Frecuencia.xlsx", tests_d.t12),
   "t13": ("13_DGA_Gases_Disueltos.xlsx", tests_e.t13),
   "t14": ("14_Aceite_Aislante.xlsx", tests_e.t14),
   "t15": ("15_Corriente_de_Excitacion_Baja_Tension.xlsx", tests_e.t15),
   "t16": ("16_Impedancia_de_Secuencia_Cero.xlsx", tests_e.t16),
  }
  for filename,fn in names.values(): fn(str(dest/filename))
 for name in (['gen_TR-18','gen_SP-01'] if a.ejemplo=='todos' else [a.ejemplo] if a.ejemplo!='base' else []):
  spec=importlib.util.spec_from_file_location(name,Path(__file__).parent/(name+'.py')); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); print(mod.build())
 return 0
if __name__=='__main__': raise SystemExit(main())
