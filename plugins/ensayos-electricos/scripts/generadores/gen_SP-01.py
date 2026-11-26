from pathlib import Path
if __name__ == '__main__':
    import sys
    from build_all import main
    raise SystemExit(main(['--ejemplo', 'gen_SP-01'] + sys.argv[1:]))
"""SP-01. Red radial serie de 10 elementos; impedancias equivalentes de secuencia."""
from sp_lib import *

def build():
    b=SPBook('SP-01','Cortocircuito radial simplificado','Estimación radial de Ik inicial, cresta, ruptura simétrica y corriente térmica equivalente para 3F, 2F y 1F a tierra.',['IEC 60909','Chile NTSyCS'],[
        'NO reemplaza PowerFactory y no modela redes malladas. No admite aportes distribuidos, motores ni convertidores. Solo equivalente radial lejano a generadores.',
        'La secuencia cero debe ser el equivalente efectivo del camino a tierra. Un delta bloquea transferencia homopolar: no sume sin más impedancias de devanados. Incluya neutros y tierra en Z0 o Zf, sin duplicarlos.',
        'Cada impedancia se ingresa en ohm/fase a la tensión de referencia propia y se refiere al punto por (Un/Uelemento)^2. K1, K2 y K0 multiplican las impedancias; obténgalos de IEC 60909.',
        'Ib = mu·Ik e Ith = Ik·raíz(m+n) son estimaciones bajo los factores ingresados. Constantes de kappa y m/n: VERIFICAR. No se calculan correcciones completas de generadores ni caída AC próxima a máquinas.' ])
    b.sec('HIPÓTESIS Y FACTORES — VERIFICAR')
    vals=[('u','Tensión del punto de falla','kV',13.8),('f','Frecuencia','Hz',50),('c','Factor de tensión c','p.u.',1.1),('t','Duración de falla','s',0.5),('mu','Factor simétrico de ruptura mu','p.u.',1),('n','Factor térmico AC n (aporte constante)','p.u.',1),('ka','Constante kappa a','',1.02),('kb','Constante kappa b','',0.98),('kd','Constante exponencial kappa','',3),('rf','Resistencia de falla','ohm',0),('xf','Reactancia de falla','ohm',0)]
    for k,l,u,v in vals: b.kv(k,l,u,v,crit=k in ['c','mu','n','ka','kb','kd'],note='VERIFICAR; equivalente lejano a generadores.' if k in ['mu','n','ka','kb','kd','c'] else '')
    b.sec('ELEMENTOS EN SERIE — N MÁXIMO = 10; NO = EXCLUIDO')
    start=b.row; heading(b.d,start,['Activo','Elemento / tipo','Uref (kV)','R1 (ohm)','X1 (ohm)','R2 (ohm)','X2 (ohm)','R0 (ohm)','X0 (ohm)','K1','K2','K0']); b.row+=1
    # Datos lleva 12 columnas en esta plantilla; ejemplo de impedancias ya referidas a 13,8 kV.
    examples=[['Sí','Red',13.8,.06,.6,.06,.6,.12,1.2,1,1,1],['Sí','Transformador',13.8,.03,.45,.03,.45,.03,.45,1,1,1],['Sí','Cable',13.8,.08,.10,.08,.10,.25,.30,1,1,1]]
    r0=b.row
    for i in range(10):
        r=b.row; vs=examples[i] if i<3 else ['No','Otro']+[None]*10
        for j,v in enumerate(vs,1):
            put(b.d,f'{chr(64+j)}{r}',v,'crit' if j>=10 else 'in','0.000' if j>=3 else None)
            if j>=3: numeric_validation(b.d,f'{chr(64+j)}{r}',0,1e9)
        dv_list(b.d,f'A{r}',['Sí','No']); dv_list(b.d,f'B{r}',['Red','Transformador','Cable','Línea','Otro']); b.row+=1
    r1=b.row-1
    # Cálculo por elemento, con bandera local de integridad para no ignorar vacíos en SUM.
    section(b.c,4,'IMPEDANCIAS CORREGIDAS REFERIDAS AL PUNTO DE FALLA',12)
    heading(b.c,5,['Elemento','Activo','Factor base','R1 eq','X1 eq','R2 eq','X2 eq','R0 eq','X0 eq','Datos válidos'])
    for i,r in enumerate(range(r0,r1+1),6):
        put(b.c,f'A{i}',f'=Datos!B{r}','link'); put(b.c,f'B{i}',textlink(f'Datos!A{r}'),'link')
        put(b.c,f'J{i}',f'=IF(B{i}="No",1,IF(AND(B{i}="Sí",COUNT(Datos!C{r}:L{r})=10,Datos!C{r}>0,Datos!J{r}>0,Datos!K{r}>0,Datos!L{r}>0),1,0))','calc','0')
        put(b.c,f'C{i}',f'=IF(AND(B{i}="Sí",J{i}=1,ISNUMBER({b.key["u"]}),{b.key["u"]}>0),({b.key["u"]}/Datos!C{r})^2,"")','link')
        for col,src,kcorr in [('D','D','J'),('E','E','J'),('F','F','K'),('G','G','K'),('H','H','L'),('I','I','L')]:
            put(b.c,f'{col}{i}',f'=IF(AND(ISNUMBER(C{i}),J{i}=1),Datos!{src}{r}*C{i}*Datos!{kcorr}{r},"")','link','0.000000')
    b.cr=18
    ok='AND(SUM(J6:J15)=10,COUNTIF(B6:B15,"Sí")>0)'
    totals={'r1':.17,'x1':1.15,'r2':.17,'x2':1.15,'r0':.40,'x0':1.95}
    for key,col in zip(totals,'DEFGHI'): b.calc(key,key.upper()+' total corregida','ohm',f'=IF({ok},SUM({col}6:{col}15),"")',expected=totals[key])
    k=b.key; z=b.ck
    for typ,rr,xx,coef in [('3F',z['r1'],z['x1'],'1/SQRT(3)'),('2F',f'({z["r1"]}+{z["r2"]})',f'({z["x1"]}+{z["x2"]})','1'),('1F',f'({z["r1"]}+{z["r2"]}+{z["r0"]}+3*{k["rf"]})',f'({z["x1"]}+{z["x2"]}+{z["x0"]}+3*{k["xf"]})','SQRT(3)')]:
        R=.17 if typ=='3F' else .34 if typ=='2F' else .74; X=1.15 if typ=='3F' else 2.3 if typ=='2F' else 4.25
        deps=list(z.values())[:6]+([k['rf'],k['xf']] if typ=='1F' else [])
        zz=b.calc('z'+typ,'Impedancia de lazo '+typ,'ohm',guarded(deps,f'SQRT({rr}^2+{xx}^2)',f'{xx}>0'),expected=math.hypot(R,X))
        ik=1.1*13.8*({'3F':1/math.sqrt(3),'2F':1,'1F':math.sqrt(3)}[typ])/math.hypot(R,X)
        ir=b.calc('ik'+typ,'Ik inicial simétrica '+typ,'kA',guarded([k['u'],k['c'],zz],f'{k["c"]}*{k["u"]}*{coef}/{zz}',f'AND({zz}>0,{k["u"]}>0,{k["c"]}>0)'),expected=ik)
        kap=1.02+.98*math.exp(-3*R/X)
        kp=b.calc('kp'+typ,'Kappa '+typ,'',guarded(deps+[k['ka'],k['kb'],k['kd']],f'{k["ka"]}+{k["kb"]}*EXP(-{k["kd"]}*{rr}/{xx})',f'{xx}>0'),expected=kap)
        ip=b.calc('ip'+typ,'Corriente de cresta '+typ,'kA cresta',guarded([kp,ir],f'SQRT(2)*{kp}*{ir}'),expected=math.sqrt(2)*kap*ik)
        ib=b.calc('ib'+typ,'Ruptura simétrica Ib '+typ,'kA RMS',guarded([k['mu'],ir],f'{k["mu"]}*{ir}',f'AND({k["mu"]}>0,{k["mu"]}<=1)'),expected=ik)
        mm=(math.exp(4*50*.5*math.log(kap-1))-1)/(2*50*.5*math.log(kap-1))
        mr=b.calc('m'+typ,'Factor térmico DC m '+typ,'',guarded([kp,k['f'],k['t']],f'(EXP(4*{k["f"]}*{k["t"]}*LN({kp}-1))-1)/(2*{k["f"]}*{k["t"]}*LN({kp}-1))',f'AND({kp}>1,{kp}<2,{k["f"]}>0,{k["t"]}>0)'),note='VERIFICAR: expresión para aporte constante y kappa entre 1 y 2.',expected=mm)
        b.calc('ith'+typ,'Corriente térmica equivalente Ith '+typ,'kA RMS',guarded([ir,mr,k['n']],f'{ir}*SQRT({mr}+{k["n"]})',f'{k["n"]}>=0'),expected=ik*math.sqrt(mm+1))
    for name in b.norm_names:
        n=b.norm(name); limits={key:n.param(key,label,None,note='Capacidad / requisito contractual a ingresar. No existe un máximo universal de Icc.' ) for key,label in [('ik3F','Capacidad inicial (kA)'),('ip3F','Capacidad de cresta (kA)'),('ith3F','Capacidad térmica (kA)')]}
        for typ in ['3F','2F','1F']:
            for key,label in [('ik','Ik inicial'),('ip','Cresta ip'),('ib','Ruptura Ib'),('ith','Térmica Ith')]:
                kk=key+typ; n.check(label+' '+typ+' (kA)',b.ck[kk],hi=limits.get(kk),info=kk not in limits,missing=f'Datos!D{r0}',cl='IEC 60909-0:2016; cálculos de corrientes; numeral a confirmar.',note='Chile: equivalente IEC, numeral NTSyCS por confirmar.' if name.startswith('Chile') else 'Modelo radial simplificado; capacidades de proyecto, no umbral de la norma.')
    b.assumptions='10 elementos serie; aporte lejano a generadores; Z0 efectivo preparado externamente; K multiplicativos; mu=n=1 de ejemplo.'
    b.reserves='No modela mallados, motores, convertidores ni topología homopolar; capacidades vacías por no existir máximo universal.'
    b.pending='IEC 60909-0 (c, K, kappa, m/n y alcance); numeral NTSyCS; capacidades contractuales.'
    p=b.save('Cortocircuito_radial')
    # Extensión de ancho exclusiva de SP-01, antes del recálculo.
    for ws in (b.d,b.c):
        for col,w in zip('ABCDEFGHIJKL',[16,22,15,15,15,15,15,15,15,13,13,13]): ws.column_dimensions[col].width=w
        # En Datos las filas de identificación permanecen legibles mediante fusiones locales.
        ws.print_area=f'A1:L{ws.max_row}'; ws.page_setup.paperSize=ws.PAPERSIZE_A3
    b.d.column_dimensions['A'].width=54; b.d.column_dimensions['B'].width=22; b.c.column_dimensions['A'].width=56
    b.wb.save(p)
    return p


