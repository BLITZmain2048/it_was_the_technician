# -*- coding: utf-8 -*-
from xl_lib import *
from tests_a import table_header, CL_TXT

# ======================================================================
# 04  IMPEDANCIA DE CORTOCIRCUITO Y PÉRDIDAS EN CARGA
# ======================================================================
def t04(path):
    b = Book("04", "ENSAYO 04 — IMPEDANCIA DE CORTOCIRCUITO Y PÉRDIDAS EN CARGA",
             "Refiere las pérdidas en carga e impedancia medidas a corriente nominal y a la temperatura de referencia de cada norma (separando pérdidas I²R y adicionales) "
             "y las compara con lo garantizado según IEC 60076-1, IEEE C57.12.00 y criterio chileno.",
             ["4) Ensayo con el devanado BT en cortocircuito y alimentación por AT (o viceversa). Ingrese la tensión y corriente promedio de las 3 fases y la potencia trifásica total.",
              "5) Para separar I²R de las pérdidas adicionales, ingrese las resistencias entre terminales de línea de AT y BT (ensayo 02) a la temperatura del ensayo.",
              "6) Para evaluar pérdidas totales, ingrese las pérdidas en vacío corregidas (ensayo 03). La garantía de pérdidas en carga debe estar referida a la misma temperatura que la norma evaluada."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. MEDICIONES DEL ENSAYO DE CORTOCIRCUITO")
    b.kv("tap_ppal", "¿El tap ensayado es el tap principal?", "Sí / No", "Sí", dv=["Sí", "No"])
    b.kv("u_sc", "Tensión de cortocircuito medida (promedio, entre líneas, lado alimentado AT)", "kV", 11.40, "0.000")
    b.kv("i_sc", "Corriente de ensayo (promedio de fases, lado AT)", "A", 157.5, "0.00")
    b.kv("p_sc", "Pérdidas medidas (total 3 fases, con razones de instrumentos)", "kW", 125.2, "0.00")
    b.kv("th_m", "Temperatura media de devanados durante el ensayo", "°C", 40.0, "0.0")
    b.kv("r_at", "Resistencia entre terminales de línea AT a θ del ensayo", "Ω", 0.800, "0.0000")
    b.kv("r_bt", "Resistencia entre terminales de línea BT a θ del ensayo", "Ω", 0.00810, "0.00000")
    b.kv("p0_med", "Pérdidas en vacío corregidas (ensayo 03), opcional", "kW", 21.65, "0.00")
    b.kv("th_ref_iec", "Temperatura de referencia IEC", "°C", 75, "0")
    b.kv("th_ref_ieee", "Temperatura de referencia IEEE", "°C", 85, "0")
    b.sec("3. CÁLCULO (referido a corriente nominal y a temperatura de referencia)")
    r = b.row
    table_header(d, r, ["Magnitud", "Unidad", "IEC", "IEEE", "Nota"], 22)
    r += 1
    T, f3 = n["t_mat"], f'IF({n["fases"]}=3,1.5,1)'
    rows = {}
    def calc(key, label, unit, fi, fe, fmt, note=""):
        nonlocal r
        put(d, f"A{r}", label, "label"); put(d, f"B{r}", unit, "label")
        put(d, f"C{r}", fi, "calc", fmt); put(d, f"D{r}", fe, "calc", fmt); put(d, f"E{r}", note, "note")
        rows[key] = r; r += 1
    both = lambda s: (s.replace("{TH}", n["th_ref_iec"]), s.replace("{TH}", n["th_ref_ieee"]))
    calc("ki", "Factor de escala a corriente nominal (In/Im)", "", f'={n["in_at"]}/{n["i_sc"]}', f'={n["in_at"]}/{n["i_sc"]}', "0.0000")
    calc("pk_m", "Pérdidas medidas a In y θ ensayo", "kW", f'={n["p_sc"]}*C{r-1}^2', f'={n["p_sc"]}*D{r-1}^2', "0.00", "Pk = Pm·(In/Im)²")
    calc("pir", "Pérdidas I²R a In y θ ensayo", "kW", f'={f3}*({n["in_at"]}^2*{n["r_at"]}+{n["in_bt"]}^2*{n["r_bt"]})/1000',
         f'={f3}*({n["in_at"]}^2*{n["r_at"]}+{n["in_bt"]}^2*{n["r_bt"]})/1000', "0.00", "3 fases: 1,5·I²·R(entre líneas) por devanado")
    calc("pad", "Pérdidas adicionales a θ ensayo", "kW", f'=C{rows["pk_m"]}-C{rows["pir"]}', f'=D{rows["pk_m"]}-D{rows["pir"]}', "0.00")
    calc("pir_r", "Pérdidas I²R a θ de referencia", "kW", f'=C{rows["pir"]}*({T}+{n["th_ref_iec"]})/({T}+{n["th_m"]})', f'=D{rows["pir"]}*({T}+{n["th_ref_ieee"]})/({T}+{n["th_m"]})', "0.00")
    calc("pad_r", "Pérdidas adicionales a θ de referencia", "kW", f'=C{rows["pad"]}*({T}+{n["th_m"]})/({T}+{n["th_ref_iec"]})', f'=D{rows["pad"]}*({T}+{n["th_m"]})/({T}+{n["th_ref_ieee"]})', "0.00", "Disminuyen al subir la temperatura")
    calc("pk_r", "PÉRDIDAS EN CARGA a In y θ de referencia", "kW", f'=C{rows["pir_r"]}+C{rows["pad_r"]}', f'=D{rows["pir_r"]}+D{rows["pad_r"]}', "0.00")
    calc("z_m", "Impedancia de cortocircuito a θ ensayo", "%", f'={n["u_sc"]}*C{rows["ki"]}/{n["un_at"]}*100', f'={n["u_sc"]}*D{rows["ki"]}/{n["un_at"]}*100', "0.000", "Uk(In)/Un·100")
    calc("er_m", "Componente resistiva a θ ensayo", "%", f'=C{rows["pk_m"]}/{n["sn"]}*100', f'=D{rows["pk_m"]}/{n["sn"]}*100', "0.000")
    calc("ex", "Componente reactiva", "%", f'=SQRT(MAX(C{rows["z_m"]}^2-C{rows["er_m"]}^2,0))', f'=SQRT(MAX(D{rows["z_m"]}^2-D{rows["er_m"]}^2,0))', "0.000")
    calc("er_r", "Componente resistiva a θ de referencia", "%", f'=C{rows["pk_r"]}/{n["sn"]}*100', f'=D{rows["pk_r"]}/{n["sn"]}*100', "0.000")
    calc("z_r", "IMPEDANCIA a θ de referencia", "%", f'=SQRT(C{rows["er_r"]}^2+C{rows["ex"]}^2)', f'=SQRT(D{rows["er_r"]}^2+D{rows["ex"]}^2)', "0.000")
    calc("pt", "Pérdidas totales (vacío + carga)", "kW", f'=IF({n["p0_med"]}="","",{n["p0_med"]}+C{rows["pk_r"]})', f'=IF({n["p0_med"]}="","",{n["p0_med"]}+D{rows["pk_r"]})', "0.00")
    calc("pt_g", "Pérdidas totales garantizadas", "kW", f'={n["p0_gar"]}+{n["pk_gar"]}', f'={n["p0_gar"]}+{n["pk_gar"]}', "0.00")
    b.row = r + 1

    def build(nm, flavor):
        col = "D" if flavor == "IEEE" else "C"
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076-1:2011 — Impedancia de cortocircuito y pérdidas en carga",
                        "Ensayo: cl. 11.4. Tolerancias: cl. 10 (impedancia, pérdidas en carga +15 %, pérdidas totales +10 %).")
            nr.param("z1", "Tol. Z — tap principal, Z < 10 % (±%)", 10, "0.0", "Fuente secundaria contrastada (IEC 60076-1:2011).")
            nr.param("z2", "Tol. Z — tap principal, Z ≥ 10 % (±%)", 7.5, "0.0", "Fuente secundaria contrastada.")
            nr.param("z3", "Tol. Z — otras tomas, Z < 10 % (±%)", 15, "0.0", "VERIFICAR contra IEC 60076-1 cl. 10.")
            nr.param("z4", "Tol. Z — otras tomas, Z ≥ 10 % (±%)", 10, "0.0", "VERIFICAR contra IEC 60076-1 cl. 10.")
            nr.param("tpk", "Tolerancia pérdidas en carga (+%)", 15, "0.0", "Cada componente +15 %, sujeto a que el total no exceda +10 %.")
            nr.param("tpt", "Tolerancia pérdidas totales (+%)", 10, "0.0")
            cl, ver = "IEC 60076-1 cl. 10 / 11.4", "CONTRASTADO"
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Impedancia y pérdidas en carga",
                        "Tolerancias: C57.12.00 Tabla 19. Referencia de temperatura: 20 °C + elevación media nominal de devanados.")
            nr.param("z1", "Tol. Z — transformador de 2 devanados (±%)", 7.5, "0.0", "IEEE C57.12.00 Tabla 19 (de 2 devanados). VERIFICAR.")
            nr.param("z2", "Tol. Z — 3 o más devanados (±%)", 10, "0.0", "IEEE C57.12.00 Tabla 19. VERIFICAR.")
            nr.param("nw", "N° de devanados del transformador", 2, "0", "2 = dos devanados; 3 = tres o más.")
            nr.param("tpt", "Tolerancia pérdidas totales (+%)", 6, "0.0", "IEEE C57.12.00 Tabla 19 — contrastado.")
            cl, ver = "IEEE C57.12.00 Tabla 19 / C57.12.90", "VERIFICAR"
        else:
            nr = b.norm(nm, "Chile — Impedancia de cortocircuito y pérdidas en carga",
                        "Criterio por defecto: IEC 60076-1 (NCh 2). Para distribución verifique el protocolo SEC de eficiencia vigente.")
            nr.param("z1", "Tol. Z — tap principal, Z < 10 % (±%)", 10, "0.0")
            nr.param("z2", "Tol. Z — tap principal, Z ≥ 10 % (±%)", 7.5, "0.0")
            nr.param("z3", "Tol. Z — otras tomas, Z < 10 % (±%)", 15, "0.0")
            nr.param("z4", "Tol. Z — otras tomas, Z ≥ 10 % (±%)", 10, "0.0")
            nr.param("tpk", "Tolerancia pérdidas en carga (+%)", 15, "0.0")
            nr.param("tpt", "Tolerancia pérdidas totales (+%)", 10, "0.0")
            cl, ver = CL_TXT, "VERIFICAR"
        zg = n["z_gar"]
        if flavor == "IEEE":
            tz = f'=IF({nr.p["nw"]}>2,{nr.p["z2"]},{nr.p["z1"]})'
        else:
            tz = (f'=IF({n["tap_ppal"]}="Sí",IF({zg}>=10,{nr.p["z2"]},{nr.p["z1"]}),IF({zg}>=10,{nr.p["z4"]},{nr.p["z3"]}))')
        nr.param("tz", "Tolerancia de impedancia aplicable (±%)", tz, "0.0", "Calculada según tap y nivel de Z.")
        nr.sec("IMPEDANCIA DE CORTOCIRCUITO")
        nr.check("Impedancia Z a θ de referencia [%]", "Medida", f"=Datos!${col}${rows['z_r']}", f"={zg}", "dev", f"=-{nr.p['tz']}", f"={nr.p['tz']}",
                 "|Desviación| ≤ tolerancia de impedancia", cl, ver if flavor != "IEEE" else "VERIFICAR", "", "0.000")
        nr.sec("PÉRDIDAS")
        if flavor == "IEEE":
            nr.check("Pérdidas en carga a θ de referencia [kW]", "Medida", f"=Datos!${col}${rows['pk_r']}", f"={n['pk_gar']}", "info", None, None,
                     "IEEE C57.12.00 no fija tolerancia separada de pérdidas en carga: se evalúa el total", cl, "VERIFICAR", "Informativo.", "0.00")
        else:
            nr.check("Pérdidas en carga a θ de referencia [kW]", "Medida", f"=Datos!${col}${rows['pk_r']}", f"={n['pk_gar']}", "dev", None, f"={nr.p['tpk']}",
                     "Desviación vs garantizado ≤ +tolerancia", cl, ver, "", "0.00")
        nr.check("Pérdidas totales (vacío + carga) [kW]", "Medida", f"=Datos!${col}${rows['pt']}", f"=Datos!${col}${rows['pt_g']}", "dev", None, f"={nr.p['tpt']}",
                 "Desviación vs garantizado ≤ +tolerancia de pérdidas totales", cl, "CONTRASTADO" if flavor != "CL" else ver, "Requiere P0 del ensayo 03.", "0.00")
        nr.sec("INFORMATIVO")
        nr.check("Componente resistiva er a θ de referencia [%]", "Medida", f"=Datos!${col}${rows['er_r']}", None, "info", None, None, "Informativo", cl, ver, "", "0.000")
        nr.check("Componente reactiva ex [%]", "Medida", f"=Datos!${col}${rows['ex']}", None, "info", None, None, "Informativo", cl, ver, "", "0.000")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 05  RESISTENCIA DE AISLACIÓN (IR, DAR, PI)
# ======================================================================
def t05(path):
    b = Book("05", "ENSAYO 05 — RESISTENCIA DE AISLACIÓN (IR, DAR, PI)",
             "Corrige la resistencia de aislación a 20 °C, calcula DAR e índice de polarización y los clasifica. Incluye aislación del núcleo.",
             ["4) Ingrese las lecturas a 15 s, 60 s y 10 min por configuración de medida y la temperatura del aceite (parte superior).",
              "5) La corrección de temperatura usa un factor por cada 10 °C (por defecto 2,0). Cámbielo si su especificación indica otro valor.",
              "6) IEC 60076 no fija límites de aceptación para este ensayo; los criterios cargados provienen de guías de práctica (IEEE C57.152, guías de campo) y son editables."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. CONDICIONES DE MEDICIÓN")
    b.kv("th_base", "Temperatura base de corrección", "°C", 20, "0")
    b.kv("k10", "Factor de variación de IR por cada 10 °C", "×", 2.0, "0.00", note="Práctica: la IR se reduce a la mitad por cada +10 °C (NETA/Doble). VERIFICAR con su procedimiento.")
    b.kv("r_core", "Resistencia de aislación del núcleo a tierra", "MΩ", 3500, "#,##0")
    b.kv("v_core", "Tensión de ensayo del núcleo", "V", 1000, "#,##0")
    b.sec("3. MEDICIONES POR CONFIGURACIÓN")
    r = b.row
    table_header(d, r, ["Configuración de medida", "Tensión de prueba [kV]", "Temp. aceite [°C]", "R 15 s [MΩ]", "R 60 s [MΩ]", "R 10 min [MΩ]",
                        "DAR = R60/R15", "PI = R10/R60", "R60 corregida a θ base [MΩ]"], 40)
    cfg = [("AT – (BT + Tierra)", 5.0, 38, 6200, 9800, 14500), ("BT – (AT + Tierra)", 5.0, 38, 5400, 8300, 12100), ("AT – BT", 5.0, 38, 7800, 12000, 18500),
           ("(AT + BT) – Tierra", 5.0, 38, 4100, 6200, 8800), ("", None, None, None, None, None), ("", None, None, None, None, None)]
    r0 = r + 1
    for i, c in enumerate(cfg):
        rr = r0 + i
        put(d, f"A{rr}", c[0] or None, "in")
        put(d, f"B{rr}", c[1], "in", "0.0"); put(d, f"C{rr}", c[2], "in", "0.0")
        for col, v in zip("DEF", c[3:]):
            put(d, f"{col}{rr}", v, "in", "#,##0")
        put(d, f"G{rr}", f'=IF(OR(D{rr}="",E{rr}="",D{rr}=0),"",E{rr}/D{rr})', "calc", "0.00")
        put(d, f"H{rr}", f'=IF(OR(E{rr}="",F{rr}="",E{rr}=0),"",F{rr}/E{rr})', "calc", "0.00")
        put(d, f"I{rr}", f'=IF(OR(E{rr}="",C{rr}=""),"",E{rr}*{n["k10"]}^(({n["th_base"]}-C{rr})/10*-1))', "calc", "#,##0")
    NC = len(cfg)
    b.row = r0 + NC + 1

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076 — Resistencia de aislación",
                        "IEC 60076-1/-3 no establece valores mínimos de aceptación para la resistencia de aislación. Se muestran valores calculados (informativos) y límites de práctica editables.")
            cl = "IEC 60076-3 (sin criterio numérico)"
            nr.param("rmin", "R60 mínima a θ base [MΩ] (límite de especificación)", None, "#,##0", "Sin valor normativo: ingrese el de su especificación o déjelo vacío.")
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.152 — Resistencia de aislación, DAR e índice de polarización",
                        "IEEE C57.152 trata la IR como ensayo de tendencia; los límites son de práctica (guías de campo). Edite según su procedimiento.")
            cl = "IEEE C57.152 (guía de campo)"
            nr.param("rmin", "R60 mínima a θ base [MΩ] (práctica, equipo nuevo)", 1000, "#,##0", "~1000 MΩ a 20 °C en equipos nuevos (Prolec; guía MINEM). No normativo.")
        else:
            nr = b.norm(nm, "Chile — Resistencia de aislación",
                        "Sin norma NCh específica identificada para el criterio de aceptación en equipo de potencia: se aplican límites de práctica y de la especificación del mandante.")
            cl = "Especificación del mandante / práctica"
            nr.param("rmin", "R60 mínima a θ base [MΩ]", 1000, "#,##0", "Editable según especificación.")
        nr.param("pi_ok", "PI — límite 'bueno' (≥)", 1.1, "0.00", "Guía MINEM: transformadores grandes 1,10–1,30; <1,0 requiere acción correctiva.")
        nr.param("pi_reg", "PI — límite 'regular' (≥)", 1.0, "0.00")
        nr.param("dar_ok", "DAR — límite 'bueno' (≥)", 1.25, "0.00", "Valor de práctica (IEEE 43 para máquinas rotativas). VERIFICAR.")
        nr.param("dar_reg", "DAR — límite 'regular' (≥)", 1.0, "0.00")
        nr.param("pi_skip", "Si R60 corregida supera este valor [MΩ] el PI puede no ser concluyente", 5000, "#,##0", "Criterio de práctica: PI poco sensible con aislación muy alta.")
        nr.param("rcore", "R mínima núcleo–tierra [MΩ] (equipo nuevo)", 1000, "#,##0", "Guía MINEM: > 1000 MΩ nuevo; 100–1000 aceptable en servicio; < 10 MΩ investigar.")
        ver = "VERIFICAR"
        nr.sec("RESISTENCIA DE AISLACIÓN DE DEVANADOS")
        for i in range(NC):
            rr = r0 + i
            pt = f'=IF(Datos!$A${rr}="","",Datos!$A${rr})'
            if flavor == "IEC":
                nr.check("R60 corregida a θ base [MΩ]", pt, f"=Datos!$I${rr}", None, "rng", f'=IF({nr.p["rmin"]}="","",{nr.p["rmin"]})', None, "R60 ≥ mínimo (si se definió)", cl, "VERIFICAR", "", "#,##0")
            else:
                nr.check("R60 corregida a θ base [MΩ]", pt, f"=Datos!$I${rr}", None, "rng", f'={nr.p["rmin"]}', None, "R60 corregida ≥ mínimo", cl, ver, "", "#,##0")
            nr.check("Índice de polarización PI", pt, f"=Datos!$H${rr}", None, "gradeH", f'={nr.p["pi_ok"]}', f'={nr.p["pi_reg"]}',
                     "≥ 'bueno': CUMPLE; ≥ 'regular': OBSERVAR; menor: NO CUMPLE", cl, ver, "Con IR muy alta el PI puede ser poco concluyente.", "0.00")
            nr.check("Relación de absorción dieléctrica DAR", pt, f"=Datos!$G${rr}", None, "gradeH", f'={nr.p["dar_ok"]}', f'={nr.p["dar_reg"]}',
                     "≥ 'bueno': CUMPLE; ≥ 'regular': OBSERVAR; menor: NO CUMPLE", cl, ver, "", "0.00")
        nr.sec("AISLACIÓN DEL NÚCLEO")
        nr.check("Resistencia núcleo–tierra [MΩ]", "Núcleo", f'=IF({n["r_core"]}="","",{n["r_core"]})', None, "rng", f'={nr.p["rcore"]}', None, "R ≥ mínimo (equipo nuevo)", "Guía MINEM (Perú) Tabla 15", "CONTRASTADO", "", "#,##0")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)
