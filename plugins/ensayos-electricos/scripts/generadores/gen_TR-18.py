from pathlib import Path
if __name__ == '__main__':
    import sys
    from build_all import main
    raise SystemExit(main(['--ejemplo', 'gen_TR-18'] + sys.argv[1:]))
from j01_common import *

def build():
    names=['IEC 60076-5','IEEE C57.12.00','Chile TR corto']
    b=JBook('TR-18','Resistencia al cortocircuito: verificación',
      'Separa la comparación pre/post ensayo de la verificación de corrientes y capacidad declarada de diseño. No certifica el ensayo por cálculo.',names,
      ['Si el ensayo directo no es práctico, solicite una evaluación de diseño y evidencia de experiencia/ensayos según el marco contractual. Este cálculo no lo reemplaza.',
       'Tolerancia de reactancia 5 %: ejemplo de especificación contractual, no transcripción de IEC ni IEEE. El valor real depende de categoría, construcción y edición: VERIFICAR.',
       'Corriente trifásica en terminales, sin contribuciones de motores ni impedancia de falla. R y X de fuente y transformador deben estar en la misma base Sn/Un.',
       'Factor de cresta kappa ingresado por usuario: i_p = sqrt(2) kappa I_sim. No es el factor total sqrt(2) kappa ni un multiplicador de corriente RMS.',
       'La comparación I²t con capacidad declarada es una verificación térmica simplificada; no calcula fuerzas, esfuerzos de bobinas ni acredita integridad mecánica.'])
    b.sec('PLACA, DISEÑO Y EVIDENCIA')
    for k,l,u,v in [('sn','Potencia base trifásica','kVA',30000),('u','Tensión entre líneas, lado de falla','kV',13.8),
                    ('rs','Resistencia equivalente fuente, misma base','%',.3),('xs','Reactancia equivalente fuente, misma base','%',1.5),
                    ('kap','Factor de asimetría kappa','pu',1.8),('tf','Duración prevista de falla','s',2),
                    ('iw','Corriente simétrica soportada declarada','kA',12),('pw','Corriente de cresta soportada declarada','kA',32),
                    ('tw','Duración de la capacidad térmica declarada','s',2)]: b.kv(k,l,u,v,'0.000')
    b.kv('dis','Construcción / bobinas / sujeción / documento diseño','', 'Núcleo 3 columnas / discos / DOC-DISEÑO-EJEMPLO')
    b.kv('directo','Ensayo directo realizado','', 'No',dv=['Si','No'])
    b.kv('evidencia','Informe de ensayo / verificación de diseño','', 'EJEMPLO: sustituir por informe trazable')
    b.kv('fra','Comparación FRA y revisión visual','', 'Pendiente',dv=['Concordante','Investigar','Pendiente'])
    b.sec('IMPEDANCIA Y REACTANCIA PRE/POST: MISMA TOMA, BASE Y CONDICIONES')
    for k,l,v in [('zpre','Impedancia Z antes del ensayo',10.5),('zpost','Impedancia Z después del ensayo',10.6),
                  ('xpre','Reactancia X antes del ensayo',10.3),('xpost','Reactancia X después del ensayo',10.4)]: b.kv(k,l,'%',v,'0.000')
    b.kv('cond','Condiciones de comparación','', 'Misma toma, temperatura y método; registrar mediciones de las tres fases en informe')
    w=b.calc(); w.column_dimensions['A'].width=65; w.column_dimensions['B'].width=16; w.column_dimensions['C'].width=24
    for col in 'DEFGHIJKLM': w.column_dimensions[col].width=12
    p=b.key
    forms=[('Variación Z firmada','%',f'IF(OR(COUNT({p["zpre"]},{p["zpost"]})<>2,{p["zpre"]}<=0,{p["zpost"]}<=0),"",100*({p["zpost"]}-{p["zpre"]})/{p["zpre"]})'),
           ('Variación X firmada','%',f'IF(OR(COUNT({p["xpre"]},{p["xpost"]})<>2,{p["xpre"]}<=0,{p["xpost"]}<=0),"",100*({p["xpost"]}-{p["xpre"]})/{p["xpre"]})'),
           ('Variación X absoluta','%', 'IF(C5="","",ABS(C5))'),
           ('R del transformador en base común','%',f'IF(OR(COUNT({p["zpre"]},{p["xpre"]})<>2,{p["zpre"]}<{p["xpre"]},{p["xpre"]}<0),"",SQRT({p["zpre"]}^2-{p["xpre"]}^2))'),
           ('R total','%',f'IF(OR(C7="",NOT(ISNUMBER({p["rs"]})),{p["rs"]}<0),"",C7+{p["rs"]})'),
           ('X total','%',f'IF(OR(NOT(ISNUMBER({p["xs"]})),NOT(ISNUMBER({p["xpre"]})),{p["xs"]}<0,{p["xpre"]}<0),"",{p["xpre"]}+{p["xs"]})'),
           ('Z total','%', 'IF(COUNT(C8:C9)<>2,"",SQRT(C8^2+C9^2))'),
           ('Corriente simétrica calculada','kA',f'IF(OR(C10="",C10<=0,COUNT({p["sn"]},{p["u"]})<>2,{p["u"]}<=0,{p["sn"]}<=0),"",{p["sn"]}/(SQRT(3)*{p["u"]})/(C10/100)/1000)'),
           ('Corriente de cresta calculada','kA',f'IF(OR(C11="",NOT(ISNUMBER({p["kap"]})),{p["kap"]}<1,{p["kap"]}>2),"",SQRT(2)*{p["kap"]}*C11)'),
           ('Demanda térmica I²t','kA²s',f'IF(OR(C11="",NOT(ISNUMBER({p["tf"]})),{p["tf"]}<=0),"",C11^2*{p["tf"]})'),
           ('Capacidad térmica declarada I²t','kA²s',f'IF(OR(COUNT({p["iw"]},{p["tw"]})<>2,{p["iw"]}<=0,{p["tw"]}<=0),"",{p["iw"]}^2*{p["tw"]})')]
    header(w,3,['Magnitud','Unidad','Resultado'])
    for r,(l,u,f) in enumerate(forms,4): put(w,f'A{r}',l,'label'); put(w,f'B{r}',u,'label'); put(w,f'C{r}','='+f,'calc','0.000000'); w.row_dimensions[r].height=30
    z=math.sqrt((math.sqrt(10.5**2-10.3**2)+.3)**2+(10.3+1.5)**2); current=30000/(math.sqrt(3)*13.8)/(z/100)/1000
    for c,v in [('C4',(.1/10.5)*100),('C5',(.1/10.3)*100),('C7',math.sqrt(10.5**2-10.3**2)),('C10',z),('C11',current),('C12',math.sqrt(2)*1.8*current),('C13',current**2*2),('C14',288)]: add_independent(b,'Calculo!'+c,v)
    for nm in names:
        n=b.norm(nm,nm+' - comparación y verificaciones de diseño','CUMPLE se limita a las verificaciones cargadas; no acredita que se realizó ni aprobó un ensayo directo.')
        n.param('dx','Variación máxima |ΔX| [%]',5,'0.000',note='Ejemplo contractual. Criterio normativo por categoría, diseño y edición pendiente: VERIFICAR.')
        n.param('sym','Capacidad simétrica declarada [kA]',link(p['iw']),'0.000',editable=False)
        n.param('peak','Capacidad de cresta declarada [kA]',link(p['pw']),'0.000',editable=False)
        n.param('thermal','Capacidad térmica declarada [kA²s]',link('Calculo!C14'),'0.000',editable=False)
        dx=check(n,'Variación reactancia |ΔX| [%]','Calculo!C6',limit=n.p['dx'],note='Compare todas las fases y posiciones exigidas; una sola lectura no certifica el conjunto.')
        sy=check(n,'Corriente simétrica [kA]','Calculo!C11',limit=n.p['sym'])
        pk=check(n,'Corriente de cresta [kA]','Calculo!C12',limit=n.p['peak'])
        th=check(n,'Demanda térmica [kA²s]','Calculo!C13',limit=n.p['thermal'])
        check(n,'Variación de impedancia Z [%]','Calculo!C4','info',note='La tolerancia relevante al ensayo se carga para X. Z no reemplaza X.')
        check(n,'FRA / inspección visual',p['fra'],'info',note='Investigación independiente; registrar curva e informe. No convertir este texto en aprobación numérica.')
        check(n,'Ensayo directo realizado',p['directo'],'info',note='Si No, utilizar verificación de diseño documental conforme al contrato; este libro no certifica resistencia mecánica.')
        add_test(b,nm+' reactancia fuera de límite y capacidades insuficientes',
                 {refaddr(p['xpost']):11.5,refaddr(p['iw']):5,refaddr(p['pw']):10},{dx:'NO CUMPLE',sy:'NO CUMPLE',pk:'NO CUMPLE',th:'NO CUMPLE'})
        add_test(b,nm+' borde y recuperación',{f'{nm}!D4':'=Calculo!C6',refaddr(p['iw']):'=Calculo!C11',refaddr(p['pw']):'=Calculo!C12'},{dx:'CUMPLE',sy:'CUMPLE',pk:'CUMPLE',th:'CUMPLE'})
    add_test(b,'X inicial cero deja comparación vacía',{refaddr(p['xpre']):0},{names[0]+'!I10':''})
    add_test(b,'Z menor que X invalida cálculo físico',{refaddr(p['zpre']):5},{'Calculo!C7':'','Calculo!C11':'','Resumen!H7':'OBSERVAR'})
    add_test(b,'Dato de fuente ausente no se interpreta como cero',{refaddr(p['rs']):None},{'Calculo!C11':'','Resumen!H7':'OBSERVAR'})
    add_test(b,'Límite de reactancia ausente no se convierte en cero',{'IEC 60076-5!D4':None},{'IEC 60076-5!I10':'','Resumen!H7':'OBSERVAR'})
    return b.save('Resistencia_al_Cortocircuito')


