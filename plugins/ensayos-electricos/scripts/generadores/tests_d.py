# -*- coding: utf-8 -*-
import math
from xl_lib import *
from tests_a import table_header, CL_TXT
from openpyxl.chart import ScatterChart, Reference, Series

# ======================================================================
# 10  CALENTAMIENTO (ELEVACIÓN DE TEMPERATURA)
# ======================================================================
def t10(path):
    b = Book("10", "ENSAYO 10 — CALENTAMIENTO (ELEVACIÓN DE TEMPERATURA)",
             "Calcula la elevación de temperatura del aceite superior, de los devanados (método de resistencia con extrapolación a t = 0) y del punto caliente, "
             "corregida a pérdidas y corriente nominales, y la compara con los límites de IEC 60076-2 e IEEE C57.12.00.",
             ["4) Fase 1 (pérdidas totales): ingrese temperaturas estabilizadas de aceite superior/inferior y ambiente, y las pérdidas efectivamente inyectadas.",
              "5) Fase 2 (corriente nominal, ~1 h): ingrese temperaturas de aceite al desconectar y las lecturas de resistencia en caliente tras la desconexión (extrapolación lineal a t = 0).",
              "6) Los exponentes x e y se asignan según la refrigeración (editables). El factor de punto caliente H es un supuesto de diseño: ingrese el del fabricante."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. PARÁMETROS Y EXPONENTES")
    b.kv("x_exp", "Exponente x (aceite): Δθ ∝ (P/Pensayo)^x", "", f'=IF({n["refrig"]}="ONAN",0.8,IF(OR({n["refrig"]}="ONAF",{n["refrig"]}="OFAF"),0.9,1))', "0.00", note="IEC 60076-2: ONAN 0,8; ONAF/OFAF 0,9; ODAF 1,0 (VERIFICAR). Editable.")
    b.kv("y_exp", "Exponente y (gradiente de devanado): g ∝ (I/In)^y", "", f'=IF({n["refrig"]}="ODAF",2,1.6)', "0.00", note="IEC 60076-2: 1,6 (ON/OF), 2,0 (OD) (VERIFICAR). Editable.")
    b.kv("h_hs", "Factor de punto caliente H", "", 1.3, "0.00", note="Dato de diseño del fabricante (típico 1,1–1,3).")
    b.kv("alt", "Altitud de instalación", "m s.n.m.", 1000, "#,##0", note="Chile: minería y altiplano pueden superar 1000 m (ver reducción de límite en hojas normativas).")
    b.sec("3. FASE 1 — ENSAYO A PÉRDIDAS TOTALES (aceite)")
    b.kv("amb1", "Temperatura ambiente / medio refrigerante promedio", "°C", 22.0, "0.0")
    b.kv("top1", "Temperatura de aceite superior estabilizada", "°C", 74.5, "0.0")
    b.kv("bot1", "Temperatura de aceite inferior estabilizada (o promedio de radiadores)", "°C", 49.0, "0.0")
    b.kv("p_test", "Pérdidas totales inyectadas en el ensayo", "kW", 146.0, "0.00")
    b.kv("p_rated", "Pérdidas totales nominales (referencia)", "kW", f'={n["p0_gar"]}+{n["pk_gar"]}', "0.00", note="Por defecto, las garantizadas; reemplace por las medidas en ensayos 03/04 si corresponde.")
    b.kv("drift", "Variación de temp. de aceite superior en las últimas 3 h", "K/h", 0.6, "0.00")
    b.sec("4. FASE 2 — ENSAYO A CORRIENTE NOMINAL Y MEDICIÓN DE RESISTENCIA")
    b.kv("i_ratio", "Corriente de ensayo / corriente nominal", "pu", 1.0, "0.000")
    b.kv("amb2", "Temperatura ambiente durante la fase 2", "°C", 22.0, "0.0")
    b.kv("top2", "Temperatura de aceite superior al desconectar", "°C", 73.0, "0.0")
    b.kv("bot2", "Temperatura de aceite inferior al desconectar", "°C", 48.5, "0.0")
    b.kv("th1", "Temperatura de devanados en frío (resistencia fría R1)", "°C", 22.0, "0.0")
    b.kv("npts", "N° de puntos de enfriamiento usados en la extrapolación", "", 6, "0", dv=["3", "4", "5", "6", "7", "8"])
    r = b.row
    table_header(d, r, ["Tiempo tras desconexión [s]", "", "Devanado AT [mΩ]", "Devanado BT [mΩ]"], 32)
    put(d, f"A{r+1}", "R en frío R1 [mΩ]", "label"); put(d, f"C{r+1}", 700.0, "in", "0.000"); put(d, f"D{r+1}", 8.00, "in", "0.0000")
    rc = r + 1
    r0 = r + 2
    ts = [60, 90, 120, 150, 180, 240, None, None]
    r0at, r0bt = 848.4, 9.603
    for i, t in enumerate(ts):
        rr = r0 + i
        put(d, f"A{rr}", t, "in", "0")
        if t is None:
            put(d, f"C{rr}", None, "in", "0.000"); put(d, f"D{rr}", None, "in", "0.0000")
        else:
            put(d, f"C{rr}", round(r0at - 0.020 * t + 0.00002 * t * t, 3), "in", "0.000")
            put(d, f"D{rr}", round(r0bt - 0.00024 * t + 0.0000002 * t * t, 4), "in", "0.0000")
    rl = r0 + len(ts) - 1
    b.row = rl + 2
    b.sec("5. CÁLCULO (referido a pérdidas y corriente nominales)")
    r = b.row
    table_header(d, r, ["Magnitud", "Unidad", "Devanado AT", "Devanado BT", "Nota"], 22)
    r += 1
    T = n["t_mat"]
    rows = {}
    def calc(key, label, unit, fa, fb, fmt, note=""):
        nonlocal r
        put(d, f"A{r}", label, "label"); put(d, f"B{r}", unit, "label")
        put(d, f"C{r}", fa, "calc", fmt); put(d, f"D{r}", fb, "calc", fmt); put(d, f"E{r}", note, "note")
        rows[key] = r; r += 1
    tt = f"$A${r0}:INDEX($A${r0}:$A${rl},{n['npts']})"
    def fcast(col):
        return f'=FORECAST(0,{col}${r0}:INDEX({col}${r0}:{col}${rl},{n["npts"]}),$A${r0}:INDEX($A${r0}:$A${rl},{n["npts"]}))'
    calc("r0", "Resistencia extrapolada a t = 0", "mΩ", fcast("C"), fcast("D"), "0.000", "Regresión lineal R(t); verifique que los puntos estén en la zona lineal")
    calc("tw", "Temperatura media del devanado al desconectar", "°C", f'=(C{r-1}/C{rc})*({T}+{n["th1"]})-{T}', f'=(D{r-1}/D{rc})*({T}+{n["th1"]})-{T}', "0.0", "θw = R0/R1·(T+θ1) − T")
    calc("oil2", "Temperatura media del aceite al desconectar", "°C", f'=({n["top2"]}+{n["bot2"]})/2', f'=({n["top2"]}+{n["bot2"]})/2', "0.0")
    calc("g_t", "Gradiente devanado–aceite medido (g)", "K", f'=C{rows["tw"]}-C{rows["oil2"]}', f'=D{rows["tw"]}-D{rows["oil2"]}', "0.0")
    calc("g_r", "Gradiente a corriente nominal", "K", f'=C{rows["g_t"]}*(1/{n["i_ratio"]})^{n["y_exp"]}', f'=D{rows["g_t"]}*(1/{n["i_ratio"]})^{n["y_exp"]}', "0.0", "g·(In/Iensayo)^y")
    f_p = f'({n["p_rated"]}/{n["p_test"]})^{n["x_exp"]}'
    calc("top_r", "Elevación aceite superior (nominal)", "K", f'=({n["top1"]}-{n["amb1"]})*{f_p}', f'=({n["top1"]}-{n["amb1"]})*{f_p}', "0.0", "Δθ·(Pn/Pensayo)^x")
    calc("oil_r", "Elevación aceite promedio (nominal)", "K", f'=(({n["top1"]}+{n["bot1"]})/2-{n["amb1"]})*{f_p}', f'=(({n["top1"]}+{n["bot1"]})/2-{n["amb1"]})*{f_p}', "0.0")
    calc("w_r", "ELEVACIÓN MEDIA DEL DEVANADO (nominal)", "K", f'=C{rows["oil_r"]}+C{rows["g_r"]}', f'=D{rows["oil_r"]}+D{rows["g_r"]}', "0.0")
    calc("hs_r", "ELEVACIÓN DEL PUNTO CALIENTE (calculada)", "K", f'=C{rows["top_r"]}+{n["h_hs"]}*C{rows["g_r"]}', f'=D{rows["top_r"]}+{n["h_hs"]}*D{rows["g_r"]}', "0.0", "Δθ_top + H·g")
    b.row = r + 1

    def build(nm, flavor):
        if flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Elevación de temperatura",
                        "Límites: C57.12.00 Tabla 4 (sistema 65 °C: devanado medio 65 °C, punto caliente 80 °C). Ensayo: C57.12.90.")
            cl = "IEEE C57.12.00 Tabla 4 / C57.12.90"
            nr.param("l_top", "Límite elevación aceite superior [K]", 65, "0.0", "Sistema de 65 °C. VERIFICAR.")
            nr.param("l_w", "Límite elevación media de devanado [K]", 65, "0.0", "55 °C para sistema de 55 °C.")
            nr.param("l_hs", "Límite elevación de punto caliente [K]", 80, "0.0", "VERIFICAR.")
            nr.param("amb_lo", "Ambiente durante ensayo — mínimo [°C]", 10, "0", "C57.12.90: 10–40 °C. VERIFICAR.")
            nr.param("amb_hi", "Ambiente durante ensayo — máximo [°C]", 40, "0")
            nr.param("dr", "Variación máx. de aceite superior [K/h] (estabilización)", 1.0, "0.0", "Hasta ≤ 1 K/h durante 3 h (VERIFICAR).")
        else:
            nr = b.norm(nm, "IEC 60076-2 — Calentamiento" if flavor == "IEC" else "Chile — Calentamiento (con corrección por altitud)",
                        "Límites: IEC 60076-2 (aceite 60 K, devanado medio 65 K, punto caliente 78 K con ambiente de referencia 20 °C). Ensayo con corrección a pérdidas y corriente nominales." if flavor == "IEC" else
                        "Criterio por defecto IEC 60076-2 (NCh 2). En instalaciones sobre 1000 m s.n.m. se debe reducir el límite o diseñar para la altitud: ingrese la reducción.")
            cl = "IEC 60076-2" if flavor == "IEC" else CL_TXT
            nr.param("l_top", "Límite elevación aceite superior [K]", 60, "0.0", "IEC 60076-2:2011 (VERIFICAR).")
            nr.param("l_w", "Límite elevación media de devanado [K]", 65, "0.0", "70 K si refrigeración dirigida (OD). VERIFICAR.")
            nr.param("l_hs", "Límite elevación de punto caliente [K]", 78, "0.0", "VERIFICAR.")
            nr.param("amb_lo", "Ambiente durante ensayo — mínimo [°C]", 10, "0", "IEC 60076-2: 10–40 °C. VERIFICAR.")
            nr.param("amb_hi", "Ambiente durante ensayo — máximo [°C]", 40, "0")
            nr.param("dr", "Variación máx. de aceite superior [K/h] (estabilización)", 1.0, "0.0", "≤ 1 K/h durante 3 h consecutivas (VERIFICAR).")
        nr.param("alt", "Reducción del límite por altitud [K]", 0, "0.0", "Editable. Aplique la reducción de IEC 60076-2 / especificación si el equipo opera sobre 1000 m y se ensayó a menor altitud.")
        ver = "VERIFICAR"
        nr.sec("CONDICIONES DEL ENSAYO")
        nr.check("Temperatura ambiente fase 1 [°C]", "Fase 1", f"={n['amb1']}", None, "rng", f"={nr.p['amb_lo']}", f"={nr.p['amb_hi']}", "Dentro del rango permitido", cl, ver, "", "0.0")
        nr.check("Temperatura ambiente fase 2 [°C]", "Fase 2", f"={n['amb2']}", None, "rng", f"={nr.p['amb_lo']}", f"={nr.p['amb_hi']}", "Dentro del rango permitido", cl, ver, "", "0.0")
        nr.check("Estabilización de aceite superior [K/h]", "Fase 1", f"={n['drift']}", None, "rng", None, f"={nr.p['dr']}", "Variación ≤ límite", cl, ver, "", "0.00")
        nr.sec("ELEVACIONES DE TEMPERATURA (referidas a condiciones nominales)")
        nr.check("Elevación aceite superior [K]", "—", f"=Datos!$C${rows['top_r']}", None, "rng", None, f"={nr.p['l_top']}-{nr.p['alt']}", "≤ límite", cl, ver, "", "0.0")
        for col, w in (("C", "Devanado AT"), ("D", "Devanado BT")):
            nr.check("Elevación media del devanado [K]", w, f"=Datos!${col}${rows['w_r']}", None, "rng", None, f"={nr.p['l_w']}-{nr.p['alt']}", "≤ límite", cl, ver, "", "0.0")
            nr.check("Elevación del punto caliente [K]", w, f"=Datos!${col}${rows['hs_r']}", None, "rng", None, f"={nr.p['l_hs']}-{nr.p['alt']}", "≤ límite", cl, ver, "Calculada con el factor H ingresado.", "0.0")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 11  NIVEL DE RUIDO
# ======================================================================
def t11(path):
    b = Book("11", "ENSAYO 11 — NIVEL DE RUIDO AUDIBLE",
             "Corrige el ruido de fondo (K1) y del recinto (K2), calcula el nivel de presión sonora ponderado A promedio y la potencia acústica L_WA por el método del contorno "
             "(IEC 60076-10), y verifica lo garantizado y, en Chile, el límite de inmisión del D.S. 38/2011 MMA.",
             ["4) Mida con el transformador energizado y con el fondo (transformador desenergizado) en cada punto del contorno (0,3 m refrigeración natural; 2 m con ventiladores).",
              "5) Hoja Chile: ingrese la zona de recepción y el NPC medido en el receptor (límite de la vivienda/predio vecino) para verificar el D.S. 38/2011."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. GEOMETRÍA Y GARANTÍAS")
    b.kv("L", "Largo del tanque (L)", "m", 5.2, "0.00")
    b.kv("W", "Ancho del tanque (W)", "m", 2.6, "0.00")
    b.kv("hs", "Altura de la superficie de medición hs", "m", 3.1, "0.00", note="IEC 60076-10: altura del tanque (+ mitad de la altura de refrigeradores si corresponde)")
    b.kv("dist", "Distancia de medición al equipo", "m", 0.3, "0.00", note="0,3 m (ONAN) — 2 m con ventiladores (ONAF/ODAF)")
    b.kv("lm", "Perímetro del contorno de medición lm — calculado", "m", f'=2*({n["L"]}+{n["W"]})+2*PI()*{n["dist"]}', "0.00", calc=True)
    b.kv("S", "Superficie de medición S = 1,25·hs·lm — calculada", "m²", f'=1.25*{n["hs"]}*{n["lm"]}', "0.0", calc=True)
    b.kv("k2", "Corrección ambiental K2 (reflexiones del recinto)", "dB", 0.0, "0.0", note="Campo libre/exterior: 0 dB. Recinto: según IEC 60076-10 Anexo A.")
    b.kv("lp_gar", "Nivel de presión sonora garantizado L_pA", "dB(A)", 66.0, "0.0")
    b.kv("lw_gar", "Nivel de potencia acústica garantizado L_WA", "dB(A)", 86.0, "0.0")
    b.sec("3. PUNTOS DE MEDICIÓN (dB(A))")
    r = b.row
    table_header(d, r, ["Punto N°", "L con equipo energizado [dB(A)]", "L de fondo [dB(A)]", "ΔL = energizado − fondo [dB]", "K1 [dB]", "L corregido [dB(A)]", "Energía 10^(0,1·L)"], 45)
    r0 = r + 1
    NP = 20
    ex = [(62.4, 39.0), (63.1, 39.5), (62.8, 38.8), (63.6, 40.1), (64.0, 39.2), (63.3, 38.9), (62.2, 39.8), (62.9, 40.0), (63.5, 39.4), (63.0, 39.1)]
    for i in range(NP):
        rr = r0 + i
        e = ex[i] if i < len(ex) else (None, None)
        put(d, f"A{rr}", i + 1, "label", "0")
        put(d, f"B{rr}", e[0], "in", "0.0"); put(d, f"C{rr}", e[1], "in", "0.0")
        put(d, f"D{rr}", f'=IF(OR(B{rr}="",C{rr}=""),"",B{rr}-C{rr})', "calc", "0.0")
        put(d, f"E{rr}", f'=IF(D{rr}="","",IF(D{rr}>=10,0,IF(D{rr}<=0,"",-10*LOG10(1-10^(-D{rr}/10)))))', "calc", "0.00")
        put(d, f"F{rr}", f'=IF(OR(B{rr}="",E{rr}=""),"",B{rr}-E{rr}-{n["k2"]})', "calc", "0.0")
        put(d, f"G{rr}", f'=IF(F{rr}="","",10^(0.1*F{rr}))', "calc", "0.000E+00")
    rl = r0 + NP - 1
    b.row = rl + 2
    b.sec("4. RESULTADOS")
    b.kv("npts", "N° de puntos válidos", "", f"=COUNT(F{r0}:F{rl})", "0", calc=True)
    b.kv("dlmin", "ΔL mínimo", "dB", f'=IF(COUNT(D{r0}:D{rl})=0,"",MIN(D{r0}:D{rl}))', "0.0", calc=True)
    b.kv("lp", "Nivel de presión sonora promedio L_pA", "dB(A)", f'=IF({n["npts"]}=0,"",10*LOG10(SUM(G{r0}:G{rl})/{n["npts"]}))', "0.0", calc=True)
    b.kv("lw", "Nivel de potencia acústica L_WA = L_pA + 10·log10(S/S0)", "dB(A)", f'=IF({n["lp"]}="","",{n["lp"]}+10*LOG10({n["S"]}/1))', "0.0", calc=True)
    b.sec("5. CRITERIO CHILE — D.S. 38/2011 MMA (fuente fija, receptor)")
    b.kv("zona", "Zona de recepción", "", "Zona III", dv=["Zona I", "Zona II", "Zona III", "Zona IV"], note="Según uso de suelo del receptor (Plan Regulador / D.S. 38)")
    b.kv("periodo", "Período", "", "Nocturno (21–7 h)", dv=["Diurno (7–21 h)", "Nocturno (21–7 h)"])
    b.kv("npc", "Nivel de presión sonora corregido NPC medido en el receptor", "dB(A)", 47.0, "0.0")

    def checks_gar(nr, cl, ver, ref_txt=""):
        nr.param("dlmin", "ΔL mínimo para medición válida [dB]", 3, "0.0", "ΔL < 3 dB: medición inválida (IEC 60076-10).")
        nr.param("k2max", "K2 máximo admisible [dB]", 7, "0.0", "IEC 60076-10: K2 ≤ 7 dB (VERIFICAR).")
        nr.sec("VALIDEZ DE LA MEDICIÓN")
        nr.check("ΔL mínimo entre puntos [dB]", "Todos", f"={n['dlmin']}", None, "rng", f"={nr.p['dlmin']}", None, "ΔL ≥ mínimo en todos los puntos", cl, ver, "", "0.0")
        nr.check("Corrección ambiental K2 [dB]", "Recinto", f"={n['k2']}", None, "rng", None, f"={nr.p['k2max']}", "K2 ≤ máximo", cl, ver, "", "0.0")
        nr.sec("NIVELES FRENTE A LO GARANTIZADO (sin tolerancia positiva)")
        nr.check("L_pA promedio [dB(A)]", "Contorno", f"={n['lp']}", f"={n['lp_gar']}", "rng", None, f"={n['lp_gar']}", "L_pA ≤ garantizado", cl, ver, "El nivel garantizado es un máximo, sin tolerancia.", "0.0")
        nr.check("L_WA [dB(A)]", "Contorno", f"={n['lw']}", f"={n['lw_gar']}", "rng", None, f"={n['lw_gar']}", "L_WA ≤ garantizado", cl, ver, "", "0.0")

    # IEC
    nr = b.norm("IEC 60076", "IEC 60076-10 — Nivel de ruido", "Método de contorno (0,3 m), corrección K1 por ruido de fondo y K2 ambiental; potencia acústica con S = 1,25·hs·lm.")
    checks_gar(nr, "IEC 60076-10", "VERIFICAR")
    # IEEE
    nr = b.norm("IEEE C57", "IEEE C57.12.90 (cl. 13) / NEMA TR 1 — Nivel de ruido", "Medición a 0,3 m (1 ft) del contorno; el nivel garantizado/especificado es un máximo. Tablas NEMA TR 1 por kVA: ingrese el valor en 'garantizado'.")
    checks_gar(nr, "IEEE C57.12.90 cl. 13 / NEMA TR 1", "VERIFICAR")
    # Chile
    nr = b.norm("Chile NCh-SEC", "Chile — Ruido: garantía + D.S. 38/2011 MMA", "Garantía contractual (IEC 60076-10) y límite de inmisión en el receptor según D.S. 38/2011 del Ministerio del Medio Ambiente.")
    checks_gar(nr, CL_TXT, "VERIFICAR")
    ws = nr.ws
    for col, w in zip("OPQ", [14, 16, 18]):
        ws.column_dimensions[col].width = w
    ws["O3"].value = "D.S. 38/2011 MMA — Límites NPC [dB(A)] (VERIFICAR contra el decreto vigente)"; ws["O3"].font = F_BOLD
    for i, h in enumerate(["Zona", "Diurno (7–21 h)", "Nocturno (21–7 h)"]):
        c = ws.cell(4, 15 + i, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER
    for j, (z, dd, nn) in enumerate([("Zona I", 55, 45), ("Zona II", 60, 45), ("Zona III", 65, 50), ("Zona IV", 70, 70)]):
        put(ws, f"O{5+j}", z, "calc"); put(ws, f"P{5+j}", dd, "crit", "0"); put(ws, f"Q{5+j}", nn, "crit", "0")
    nr.sec("INMISIÓN EN EL RECEPTOR — D.S. 38/2011 MMA")
    lim = f'INDEX($P$5:$Q$8,MATCH({n["zona"]},$O$5:$O$8,0),MATCH({n["periodo"]},$P$4:$Q$4,0))'
    nr.check("NPC en el receptor [dB(A)]", f'={n["zona"]}&" — "&{n["periodo"]}', f"={n['npc']}", f"={lim}", "rng", None, f"={lim}", "NPC ≤ límite de la zona y período", "D.S. 38/2011 MMA (Norma de emisión de ruidos de fuentes fijas)", "VERIFICAR", "Límite = celda de tabla (editable).", "0.0")
    finalize(b, path)

# ======================================================================
# 12  FRA
# ======================================================================
def t12(path):
    b = Book("12", "ENSAYO 12 — ANÁLISIS DE RESPUESTA EN FRECUENCIA (FRA / SFRA)",
             "Compara trazas FRA (fase contra fase, o actual contra referencia) por bandas de frecuencia: coeficiente de correlación (CC), factor relativo R (DL/T 911) y error logarítmico absoluto medio, "
             "y verifica la calidad de la medición. Incluye gráfico comparativo.",
             ["4) Hoja 'Datos_FRA': pegue la frecuencia (Hz) en la columna A y hasta 6 trazas de magnitud (dB) en B:G (máx. 2000 puntos). Renombre las trazas en la fila 5.",
              "5) En 'Datos' defina hasta 6 comparaciones indicando qué traza (1 a 6) se compara con cuál. Las bandas de frecuencia son editables en 'Calc_FRA'.",
              "6) IEC 60076-18 e IEEE C57.149 no fijan criterios numéricos de aceptación para el CC: los umbrales cargados son de práctica (literatura) y deben ajustarse a su procedimiento.",
              "7) Ver gráfico en la hoja 'Grafico_FRA'."])
    b.norm_names = ["IEC 60076-18", "IEEE C57.149", "DL-T 911", "Chile NCh-SEC"]
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. CONFIGURACIÓN DE LA MEDICIÓN FRA")
    b.kv("tap_fra", "Posición del cambiador de tomas", "N°", 9, "0")
    b.kv("conf", "Configuración de conexión", "", "Extremo a extremo, sin cortocircuito", dv=["Extremo a extremo, sin cortocircuito", "Extremo a extremo, con cortocircuito", "Capacitiva entre devanados", "Inductiva entre devanados"])
    b.kv("ref_f", "Fecha de la traza de referencia", "", "2019-06-12")
    b.sec("3. COMPARACIONES A EVALUAR (trazas numeradas 1 a 6 en 'Datos_FRA')")
    r = b.row
    table_header(d, r, ["Nombre de la comparación", "Traza X (1–6)", "Traza Y (1–6)"], 30)
    comps = [("Fase A vs Fase B", 1, 2), ("Fase B vs Fase C", 2, 3), ("Fase A vs Fase C", 1, 3), ("Fase A actual vs referencia", 1, 4), (None, None, None), (None, None, None)]
    c0 = r + 1
    for i, c in enumerate(comps):
        rr = c0 + i
        put(d, f"A{rr}", c[0], "in"); put(d, f"B{rr}", c[1], "in", "0"); put(d, f"C{rr}", c[2], "in", "0")
    NC = len(comps)
    b.row = c0 + NC + 1

    # ---- Datos_FRA
    wsd = b.wb.create_sheet("Datos_FRA")
    wsd.sheet_view.showGridLines = False
    title_bar(wsd, "DATOS FRA — frecuencia y trazas de magnitud", "Pegue frecuencia [Hz] en A y magnitud [dB] en B:G desde la fila 6. Renombre las trazas en la fila 5.", 7)
    wsd.column_dimensions["A"].width = 16
    for c in "BCDEFG":
        wsd.column_dimensions[c].width = 22
    hdrs = ["Frecuencia [Hz]", "AT fase A (actual)", "AT fase B (actual)", "AT fase C (actual)", "AT fase A (referencia)", "Traza 5 (libre)", "Traza 6 (libre)"]
    for i, h in enumerate(hdrs):
        c = wsd.cell(5, i + 1, h); c.font = F_IN if i else F_HDR; c.fill = FILL_IN if i else FILL_HDR; c.alignment = CENTER; c.border = BORDER
    wsd.row_dimensions[5].height = 30
    NPTS = 400
    import random
    random.seed(7)
    def mag(lf, sh=0.0, amp=1.0):
        x = lf + sh
        return (-38 + 14 * math.cos(2 * math.pi * x * 1.05 + 0.3) + 9 * math.sin(2 * math.pi * x * 3.1) * math.exp(-(x - 1.3) / 5.0)
                + 6 * math.sin(2 * math.pi * x * 6.2 + 1.1) * amp - 3 * (x - 3))
    for i in range(NPTS):
        lf = math.log10(20) + (math.log10(2e6) - math.log10(20)) * i / (NPTS - 1)
        f = round(10 ** lf, 2)
        rr = 6 + i
        wsd.cell(rr, 1, f).font = F_IN
        vals = [mag(lf) + random.gauss(0, 0.15), mag(lf, 0.002) + random.gauss(0, 0.15), mag(lf, 0.0045, 0.97) + random.gauss(0, 0.2), mag(lf) + random.gauss(0, 0.2)]
        for j, v in enumerate(vals):
            wsd.cell(rr, 2 + j, round(v, 3)).font = F_IN
    for rr in range(6, 2006):
        for cc in range(1, 8):
            cell = wsd.cell(rr, cc)
            cell.fill = FILL_IN
            cell.font = F_IN
            cell.number_format = "#,##0.00" if cc == 1 else "0.000"
    wsd.freeze_panes = "B6"

    # ---- Calc_FRA
    wsc = b.wb.create_sheet("Calc_FRA")
    wsc.sheet_view.showGridLines = False
    title_bar(wsc, "CÁLCULO FRA — estadísticos por banda de frecuencia", "Bandas editables (celeste). CC = coeficiente de correlación de Pearson; R = −log10(1−CC) (DL/T 911); ASLE = error absoluto medio en dB.", 15)
    for col, w in zip("ABCDEFGHIJKLMNOP", [8, 28, 28, 12, 12, 6, 6, 8, 12, 12, 14, 14, 14, 11, 9, 11]):
        wsc.column_dimensions[col].width = w
    bands = [("LF (DL/T 911)", 1000, 100000), ("MF (DL/T 911)", 100000, 600000), ("HF (DL/T 911)", 600000, 1000000),
             ("Baja 20 Hz–2 kHz", 20, 2000), ("Media 2–20 kHz", 2000, 20000), ("Alta 20–200 kHz", 20000, 200000),
             ("Muy alta 200 kHz–2 MHz", 200000, 2000001), ("Total 20 Hz–2 MHz", 20, 2000001)]
    for i, h in enumerate(["N°", "Banda", "", "f1 [Hz]", "f2 [Hz]"]):
        c = wsc.cell(4, i + 1, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER
    for k, (nm_, f1, f2) in enumerate(bands):
        rr = 5 + k
        put(wsc, f"A{rr}", k + 1, "calc", "0"); put(wsc, f"B{rr}", nm_, "crit"); put(wsc, f"D{rr}", f1, "crit", "#,##0"); put(wsc, f"E{rr}", f2, "crit", "#,##0")
    NB = len(bands)
    h0 = 15
    hdr = ["Comp.", "Comparación", "Banda", "f1", "f2", "X", "Y", "n", "Σx", "Σy", "Σx²", "Σy²", "Σxy", "CC", "R (DL/T)", "ASLE [dB]"]
    for i, h in enumerate(hdr):
        c = wsc.cell(h0, i + 1, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER
    FR = "Datos_FRA!$A$6:$A$2005"
    DT = "Datos_FRA!$B$6:$G$2005"
    crow = {}
    rr = h0 + 1
    for ci in range(NC):
        for k in range(NB):
            crow[(ci, k)] = rr
            dr = c0 + ci
            put(wsc, f"A{rr}", ci + 1, "calc", "0")
            put(wsc, f"B{rr}", f'=IF(Datos!$A${dr}="","",Datos!$A${dr})', "link")
            put(wsc, f"C{rr}", f"=$B${5+k}", "calc")
            put(wsc, f"D{rr}", f"=$D${5+k}", "calc", "#,##0"); put(wsc, f"E{rr}", f"=$E${5+k}", "calc", "#,##0")
            put(wsc, f"F{rr}", f'=IF(Datos!$B${dr}="","",Datos!$B${dr})', "link"); put(wsc, f"G{rr}", f'=IF(Datos!$C${dr}="","",Datos!$C${dr})', "link")
            m = f"({FR}>=D{rr})*({FR}<E{rr})"
            X = f"INDEX({DT},0,F{rr})"; Y = f"INDEX({DT},0,G{rr})"
            ok = f'OR(F{rr}="",G{rr}="")'
            put(wsc, f"H{rr}", f'=IF({ok},"",SUMPRODUCT({m}))', "calc", "0")
            put(wsc, f"I{rr}", f'=IF({ok},"",SUMPRODUCT({m}*{X}))', "calc", "0.000")
            put(wsc, f"J{rr}", f'=IF({ok},"",SUMPRODUCT({m}*{Y}))', "calc", "0.000")
            put(wsc, f"K{rr}", f'=IF({ok},"",SUMPRODUCT({m}*{X}*{X}))', "calc", "0.000")
            put(wsc, f"L{rr}", f'=IF({ok},"",SUMPRODUCT({m}*{Y}*{Y}))', "calc", "0.000")
            put(wsc, f"M{rr}", f'=IF({ok},"",SUMPRODUCT({m}*{X}*{Y}))', "calc", "0.000")
            put(wsc, f"N{rr}", f'=IF(OR({ok},H{rr}<3),"",IFERROR((M{rr}-I{rr}*J{rr}/H{rr})/SQRT((K{rr}-I{rr}^2/H{rr})*(L{rr}-J{rr}^2/H{rr})),""))', "calc", "0.0000")
            put(wsc, f"O{rr}", f'=IF(N{rr}="","",IF(1-N{rr}<0.0000000001,10,-LOG10(1-N{rr})))', "calc", "0.00")
            put(wsc, f"P{rr}", f'=IF(OR({ok},H{rr}<1),"",SUMPRODUCT({m}*ABS({X}-{Y}))/H{rr})', "calc", "0.000")
            rr += 1
    wsc.freeze_panes = f"A{h0+1}"
    # cobertura de frecuencia
    put(wsc, "G4", "f mín [Hz]", "label", bold=True); put(wsc, "H4", "=MIN(Datos_FRA!$A$6:$A$2005)", "calc", "#,##0.0")
    put(wsc, "I4", "f máx [Hz]", "label", bold=True); put(wsc, "J4", "=MAX(Datos_FRA!$A$6:$A$2005)", "calc", "#,##0")
    put(wsc, "K4", "N° puntos", "label", bold=True); put(wsc, "L4", "=COUNT(Datos_FRA!$A$6:$A$2005)", "calc", "0")

    # ---- gráfico
    wsg = b.wb.create_sheet("Grafico_FRA")
    wsg.sheet_view.showGridLines = False
    title_bar(wsg, "GRÁFICO FRA — magnitud vs frecuencia (escala logarítmica)", None, 12)
    ch = ScatterChart()
    ch.title = "Respuesta en frecuencia — todas las trazas"
    ch.style = 2
    ch.x_axis.title = "Frecuencia [Hz]"; ch.y_axis.title = "Magnitud [dB]"
    ch.x_axis.scaling.logBase = 10
    ch.x_axis.scaling.min = 20; ch.x_axis.scaling.max = 2000000
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.x_axis.tickLblPos = "low"
    ch.x_axis.number_format = "#,##0"; ch.y_axis.number_format = "0"
    ch.height = 14; ch.width = 30
    xs = Reference(wsd, min_col=1, min_row=6, max_row=2005)
    for j in range(2, 8):
        ys = Reference(wsd, min_col=j, min_row=5, max_row=2005)
        s = Series(ys, xs, title_from_data=True)
        s.marker.symbol = "none"; s.smooth = False
        s.graphicalProperties.line.width = 12000
        ch.series.append(s)
    wsg.add_chart(ch, "A3")

    # ---- hojas normativas
    def comp_rows(fn):
        for ci in range(NC):
            fn(ci)

    def mk(nm, title, sub, cl, mode):
        nr = b.norm(nm, title, sub)
        ver = "VERIFICAR"
        if mode == "iec":
            nr.param("fmin", "Frecuencia mínima exigida [Hz]", 20, "0", "IEC 60076-18: rango 20 Hz – 2 MHz.")
            nr.param("fmax", "Frecuencia máxima exigida [Hz]", 2000000, "#,##0")
            nr.param("npmin", "N° mínimo de puntos de medición", 200, "0", "Valor de práctica (VERIFICAR contra IEC 60076-18 cl. de resolución).")
            nr.param("cc_ok", "CC — límite 'bueno' (≥)", 0.98, "0.000", "Sin criterio numérico en IEC 60076-18: valor de práctica (literatura).")
            nr.param("cc_reg", "CC — límite 'regular' (≥)", 0.96, "0.000")
            nr.sec("CALIDAD DE LA MEDICIÓN (IEC 60076-18)")
            nr.check("Frecuencia mínima medida [Hz]", "Datos_FRA", "=Calc_FRA!$H$4", None, "rng", None, f"={nr.p['fmin']}", "f mínima ≤ 20 Hz", cl, ver, "", "#,##0.0")
            nr.check("Frecuencia máxima medida [Hz]", "Datos_FRA", "=Calc_FRA!$J$4", None, "rng", f"={nr.p['fmax']}", None, "f máxima ≥ 2 MHz", cl, ver, "", "#,##0")
            nr.check("N° de puntos", "Datos_FRA", "=Calc_FRA!$L$4", None, "rng", f"={nr.p['npmin']}", None, "Puntos ≥ mínimo", cl, "VERIFICAR", "", "0")
            nr.sec("COEFICIENTE DE CORRELACIÓN POR BANDA CIGRE/IEC (comparación de trazas)")
            for ci in range(NC):
                for k in (3, 4, 5, 6):
                    rr = crow[(ci, k)]
                    nr.check("CC banda " + bands[k][0], f'=IF(Calc_FRA!$N${rr}="","",Calc_FRA!$B${rr})', f"=Calc_FRA!$N${rr}", None, "gradeH", f"={nr.p['cc_ok']}", f"={nr.p['cc_reg']}",
                             "CC ≥ 'bueno': CUMPLE; ≥ 'regular': OBSERVAR; menor: NO CUMPLE", cl + " (informativo) / práctica", ver, "Criterio de práctica no normativo.", "0.0000")
        elif mode == "ieee":
            nr.param("cc_ok", "CC — límite 'bueno' (≥)", 0.98, "0.000", "IEEE C57.149: interpretación cualitativa/estadística, sin límite normativo. Valor de práctica.")
            nr.param("cc_reg", "CC — límite 'regular' (≥)", 0.96, "0.000")
            nr.param("asle", "ASLE máximo [dB]", 1.0, "0.00", "Valor de práctica (VERIFICAR / ajustar).")
            nr.sec("COEFICIENTE DE CORRELACIÓN Y ASLE POR BANDA")
            for ci in range(NC):
                for k in (3, 4, 5, 6):
                    rr = crow[(ci, k)]
                    nr.check("CC banda " + bands[k][0], f'=IF(Calc_FRA!$N${rr}="","",Calc_FRA!$B${rr})', f"=Calc_FRA!$N${rr}", None, "gradeH", f"={nr.p['cc_ok']}", f"={nr.p['cc_reg']}",
                             "CC ≥ 'bueno': CUMPLE; ≥ 'regular': OBSERVAR; menor: NO CUMPLE", cl, ver, "Criterio de práctica no normativo.", "0.0000")
                    nr.check("ASLE banda " + bands[k][0] + " [dB]", f'=IF(Calc_FRA!$P${rr}="","",Calc_FRA!$B${rr})', f"=Calc_FRA!$P${rr}", None, "rng", None, f"={nr.p['asle']}",
                             "ASLE ≤ máximo", cl, ver, "", "0.000")
        else:  # dlt
            nr.param("lf_ok", "R_LF — normal (≥)", 2.0, "0.00", "DL/T 911: R_LF ≥ 2,0 normal; 1,0–2,0 deformación leve; 0,6–1,0 evidente; < 0,6 grave.")
            nr.param("lf_reg", "R_LF — leve (≥)", 1.0, "0.00")
            nr.param("mf_ok", "R_MF — normal (≥)", 1.0, "0.00", "DL/T 911: R_MF ≥ 1,0 normal; 0,6–1,0 leve.")
            nr.param("mf_reg", "R_MF — leve (≥)", 0.6, "0.00")
            nr.param("hf_ok", "R_HF — normal (≥)", 0.6, "0.00", "DL/T 911: R_HF ≥ 0,6 normal.")
            nr.param("hf_reg", "R_HF — leve (≥)", 0.6, "0.00")
            nr.sec("FACTOR RELATIVO R POR BANDA (DL/T 911 — referencia china, usada como criterio de práctica)")
            for ci in range(NC):
                for k, (a, bb) in ((0, ("lf_ok", "lf_reg")), (1, ("mf_ok", "mf_reg")), (2, ("hf_ok", "hf_reg"))):
                    rr = crow[(ci, k)]
                    nr.check("R banda " + bands[k][0], f'=IF(Calc_FRA!$O${rr}="","",Calc_FRA!$B${rr})', f"=Calc_FRA!$O${rr}", None, "gradeH", f"={nr.p[a]}", f"={nr.p[bb]}",
                             "R ≥ normal: CUMPLE; ≥ leve: OBSERVAR; menor: NO CUMPLE", cl, ver, "Aplicable a comparación fase–fase de AT o actual vs referencia.", "0.00")
        return nr
    mk("IEC 60076-18", "IEC 60076-18 — Medición de respuesta en frecuencia", "Requisitos de medición (rango 20 Hz–2 MHz) y comparación de trazas. La norma no fija límites numéricos de CC.", "IEC 60076-18", "iec")
    mk("IEEE C57.149", "IEEE C57.149 — Guía de aplicación e interpretación de FRA", "Interpretación por comparación (fase–fase, actual vs referencia, unidades gemelas). Sin límites numéricos normativos.", "IEEE C57.149", "ieee")
    mk("DL-T 911", "DL/T 911 — Método de FRA para deformación de devanados (referencia)", "Norma china de uso extendido en la industria. Se usa el factor relativo R por banda (LF 1–100 kHz, MF 100–600 kHz, HF 600–1000 kHz).", "DL/T 911-2016", "dlt")
    mk("Chile NCh-SEC", "Chile — FRA", "No existe norma NCh específica identificada: se aplica IEC 60076-18 / IEEE C57.149 y la práctica o especificación del mandante (umbrales editables).", "IEC 60076-18 / práctica", "iec")
    finalize(b, path)
