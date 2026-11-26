# -*- coding: utf-8 -*-
import datetime
from xl_lib import *
from tests_a import table_header, CL_TXT

# ======================================================================
# 13  ANÁLISIS DE GASES DISUELTOS (DGA)
# ======================================================================
def t13(path):
    b = Book("13", "ENSAYO 13 — ANÁLISIS DE GASES DISUELTOS EN ACEITE (DGA)",
             "Evalúa concentraciones de gases y TDCG (IEEE C57.104), tasa de generación, y diagnóstico de falla por Triángulo de Duval 1 y relaciones de gases (IEC 60599).",
             ["4) Ingrese las concentraciones en µL/L (ppm) de la muestra actual y, opcionalmente, de la muestra anterior con su fecha para calcular tasas de generación.",
              "5) El diagnóstico (Duval/IEC) solo es significativo si los gases superan los valores típicos; la plantilla lo advierte. Las zonas del triángulo se aproximan por umbrales: contraste con la figura de IEC 60599:2015."])
    b.norm_names = ["IEC 60599", "IEEE C57", "Chile NCh-SEC"]
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. MUESTRAS")
    b.kv("f_act", "Fecha de la muestra actual", "", datetime.date(2026, 9, 20), "dd-mm-yyyy")
    b.kv("f_prev", "Fecha de la muestra anterior (opcional)", "", datetime.date(2026, 3, 20), "dd-mm-yyyy")
    r = b.row
    table_header(d, r, ["Gas", "Unidad", "Muestra actual", "Muestra anterior"], 22)
    gases = [("Hidrógeno H2", 18, 14), ("Metano CH4", 12, 9), ("Etano C2H6", 9, 8), ("Etileno C2H4", 4, 3), ("Acetileno C2H2", 0.5, 0.5), ("Monóxido de carbono CO", 210, 180), ("Dióxido de carbono CO2", 1850, 1600)]
    g0 = r + 1
    gk = ["H2", "CH4", "C2H6", "C2H4", "C2H2", "CO", "CO2"]
    gr = {}
    for i, (g, a, p) in enumerate(gases):
        rr = g0 + i
        put(d, f"A{rr}", g, "label"); put(d, f"B{rr}", "µL/L", "label")
        put(d, f"C{rr}", a, "in", "0.0"); put(d, f"D{rr}", p, "in", "0.0")
        gr[gk[i]] = rr
    b.row = g0 + len(gases) + 1
    b.sec("3. CÁLCULOS")
    c = lambda k: f"$C${gr[k]}"
    p_ = lambda k: f"$D${gr[k]}"
    comb = ["H2", "CH4", "C2H6", "C2H4", "C2H2", "CO"]
    b.kv("tdcg", "TDCG actual (H2+CH4+C2H6+C2H4+C2H2+CO)", "µL/L", "=" + "+".join(c(k) for k in comb), "0.0", calc=True)
    b.kv("tdcg_p", "TDCG anterior", "µL/L", f'=IF(COUNT({p_("H2")},{p_("CO")})<2,"","' + '"&"'.join([]) + '"' + ")" if False else f'=IF(COUNT($D${gr["H2"]}:$D${gr["CO"]})<6,"",' + "+".join(p_(k) for k in comb) + ")", "0.0", calc=True)
    b.kv("dias", "Días entre muestras", "días", f'=IF(OR({n["f_act"]}="",{n["f_prev"]}=""),"",{n["f_act"]}-{n["f_prev"]})', "0", calc=True)
    b.kv("tasa", "Tasa de generación de TDCG", "µL/L/día", f'=IF(OR({n["tdcg_p"]}="",{n["dias"]}="",{n["dias"]}<=0),"",({n["tdcg"]}-{n["tdcg_p"]})/{n["dias"]})', "0.00", calc=True)
    b.kv("s3", "Σ (CH4 + C2H4 + C2H2)", "µL/L", f'={c("CH4")}+{c("C2H4")}+{c("C2H2")}', "0.00", calc=True)
    b.kv("pa", "% CH4 (Duval 1)", "%", f'=IF({n["s3"]}<=0,"",{c("CH4")}/{n["s3"]}*100)', "0.0", calc=True)
    b.kv("pb", "% C2H4 (Duval 1)", "%", f'=IF({n["s3"]}<=0,"",{c("C2H4")}/{n["s3"]}*100)', "0.0", calc=True)
    b.kv("pc", "% C2H2 (Duval 1)", "%", f'=IF({n["s3"]}<=0,"",{c("C2H2")}/{n["s3"]}*100)', "0.0", calc=True)
    a_, b_, c_ = n["pa"], n["pb"], n["pc"]
    zone = (f'=IF({a_}="","ND",IF({a_}>=98,"PD",IF(AND({c_}<4,{b_}<20),"T1",IF(AND({c_}<4,{b_}<50),"T2",IF(AND({c_}<15,{b_}>=50),"T3",'
            f'IF(AND({c_}>=13,{b_}<23),"D1",IF(AND({c_}>=13,{b_}>=23,OR({b_}<40,{c_}>=29)),"D2","DT")))))))')
    b.kv("duval", "Zona del Triángulo de Duval 1 (aproximada por umbrales)", "", zone, "@", calc=True, note="PD descargas parciales · D1/D2 descargas · T1/T2/T3 falla térmica · DT mixta")
    for i_, k_ in enumerate(["H2", "CH4", "C2H6", "C2H4", "C2H2"]):
        b.kv("sl_" + k_, f"Valor típico bajo {k_} (hoja IEC 60599) — umbral de significancia", "µL/L", f"='IEC 60599'!$P${5+i_}", "0.0", calc=True)
    b.kv("aplica", "¿Diagnóstico de falla aplicable? (algún gas supera su valor típico)", "",
         "=IF(OR(" + ",".join(f'{c(k)}>{n["sl_"+k]}' for k in ["H2", "CH4", "C2H6", "C2H4", "C2H2"]) + '),"Sí","No")', "@", calc=True,
         note="Si 'No', las relaciones/Duval no son significativas y se omiten.")
    b.kv("r1", "Relación C2H2/C2H4", "", f'=IF({c("C2H4")}=0,"",{c("C2H2")}/{c("C2H4")})', "0.000", calc=True)
    b.kv("r2", "Relación CH4/H2", "", f'=IF({c("H2")}=0,"",{c("CH4")}/{c("H2")})', "0.000", calc=True)
    b.kv("r3", "Relación C2H4/C2H6", "", f'=IF({c("C2H6")}=0,"",{c("C2H4")}/{c("C2H6")})', "0.000", calc=True)
    R1, R2, R3 = n["r1"], n["r2"], n["r3"]
    iec = (f'=IF(OR({R1}="",{R2}="",{R3}=""),"ND",IF(AND({R2}<0.1,{R3}<0.2),"PD",IF(AND({R1}>1,{R2}>=0.1,{R2}<=0.5,{R3}>1),"D1",'
           f'IF(AND({R1}>=0.6,{R1}<=2.5,{R2}>=0.1,{R2}<=1,{R3}>2),"D2",IF(AND({R1}<0.2,{R2}>1,{R3}>4),"T3",IF(AND({R1}<0.1,{R2}>1,{R3}>=1,{R3}<=4),"T2",'
           f'IF(AND({R2}>1,{R3}<1),"T1","ND")))))))')
    b.kv("iec_f", "Falla según relaciones IEC 60599 (Tabla 1)", "", iec, "@", calc=True, note="ND = no clasificada con las relaciones")
    b.row += 1

    def tdcg_cond(nr, tab_first):
        pass

    def gas_checks(nr, cl, ver, tab, cols, mode):
        """tab: dict gas->row in tabla; cols=(c_good,c_fair)"""
        nr.sec("CONCENTRACIONES INDIVIDUALES")
        for k in (gk if mode == "iec" else gk + ["TDCG"]):
            r_ = tab[k]
            meas = f"=Datos!$C${gr[k]}" if k != "TDCG" else "=Datos!" + n["tdcg"].split("!")[1]
            rr = nr.row
            if mode == "ieee":
                note = f'="Condición "&IF(D{rr}<=$P${r_},1,IF(D{rr}<=$Q${r_},2,IF(D{rr}<=$R${r_},3,4)))'
                nr.check("Concentración " + k + " [µL/L]", "Muestra actual", meas, None, "gradeL", f"=$P${r_}", f"=$Q${r_}",
                         "≤ Cond. 1: CUMPLE; Cond. 2: OBSERVAR; Cond. 3–4: NO CUMPLE", cl, ver, note, "0.0")
            else:
                nr.check("Concentración " + k + " [µL/L]", "Muestra actual", meas, None, "gradeL", f"=$P${r_}", f"=$Q${r_}",
                         "≤ típico bajo: CUMPLE; ≤ típico alto: OBSERVAR; mayor: NO CUMPLE", cl, ver, "Valores típicos (percentil 90) de la tabla.", "0.0")

    def rate_check(nr, cl, ver):
        nr.param("rg1", "Tasa TDCG 'normal' (≤) [µL/L/día]", 10, "0.0", "IEEE C57.104-2008 Tabla 3: < 10 µL/L/día.")
        nr.param("rg2", "Tasa TDCG 'vigilancia' (≤) [µL/L/día]", 30, "0.0", "10–30 µL/L/día; > 30 requiere acción (VERIFICAR).")

    def fault_checks(nr, cl, ver):
        nr.sec("DIAGNÓSTICO DE FALLA")
        sev = lambda z: (f'=IF({z}="ND","",IF(OR({z}="D1",{z}="D2",{z}="T3"),"NO CUMPLE",IF(OR({z}="PD",{z}="T1",{z}="T2",{z}="DT"),"OBSERVAR","CUMPLE")))')
        nr.check("Triángulo de Duval 1 — zona", "Muestra actual", f'=IF({n["aplica"]}="No","",{sev("Datos!"+n["duval"].split("!")[1])[1:]})', None, "manual", None, None,
                 "D1/D2/T3 → NO CUMPLE; PD/T1/T2/DT → OBSERVAR; solo si algún gas supera su valor típico", cl, "VERIFICAR",
                 f'="Zona: "&Datos!{n["duval"].split("!")[1]}', "@")
        nr.check("Relaciones IEC 60599 — falla", "Muestra actual", f'=IF({n["aplica"]}="No","",{sev("Datos!"+n["iec_f"].split("!")[1])[1:]})', None, "manual", None, None,
                 "D1/D2/T3 → NO CUMPLE; PD/T1/T2 → OBSERVAR", cl, "VERIFICAR", f'="Falla: "&Datos!{n["iec_f"].split("!")[1]}', "@")
    # ---------------- IEC
    nr = b.norm("IEC 60599", "IEC 60599:2015 — Interpretación de gases disueltos (valores típicos, relaciones, Duval)",
                "Valores típicos (percentil 90) de transformadores sin OLTC comunicante; relaciones CH4/H2, C2H4/C2H6, C2H2/C2H4 y Triángulo de Duval 1.")
    rate_check(nr, "IEC 60599", "VERIFICAR")
    ws = nr.ws
    for col, w in zip("OPQR", [12, 14, 14, 14]):
        ws.column_dimensions[col].width = w
    ws["O3"].value = "IEC 60599 — Valores típicos de concentración (µL/L) — VERIFICAR"; ws["O3"].font = F_BOLD
    for i, h in enumerate(["Gas", "Típico bajo", "Típico alto", ""]):
        cc = ws.cell(4, 15 + i, h); cc.font = F_HDR; cc.fill = FILL_HDR; cc.alignment = CENTER
    typ = {"H2": (50, 150), "CH4": (30, 130), "C2H6": (20, 90), "C2H4": (60, 280), "C2H2": (2, 20), "CO": (400, 600), "CO2": (3800, 14000)}
    tab = {}
    for i, k in enumerate(gk):
        rr = 5 + i
        put(ws, f"O{rr}", k, "calc"); put(ws, f"P{rr}", typ[k][0], "crit", "#,##0"); put(ws, f"Q{rr}", typ[k][1], "crit", "#,##0")
        tab[k] = rr
    rr = 5 + len(gk)
    put(ws, f"O{rr}", "TDCG", "calc"); put(ws, f"P{rr}", 720, "crit", "#,##0"); put(ws, f"Q{rr}", 1920, "crit", "#,##0")
    ws.cell(rr + 1, 15, "TDCG: referencia IEEE C57.104 (Cond. 1 / Cond. 2).").font = F_NOTE
    tab["TDCG"] = rr
    ws["O" + str(rr + 3)].value = None
    gas_checks(nr, "IEC 60599 Tabla A.1", "VERIFICAR", tab, ("P", "Q"), "iec")
    fault_checks(nr, "IEC 60599 (Anexo B / Tabla 1)", "VERIFICAR")
    nr.sec("TASA DE GENERACIÓN")
    nr.check("Tasa de generación de TDCG [µL/L/día]", "Entre muestras", f'={n["tasa"]}', None, "gradeL", f"={nr.p['rg1']}", f"={nr.p['rg2']}", "≤ normal: CUMPLE; ≤ vigilancia: OBSERVAR; mayor: NO CUMPLE", "IEC 60599 / IEEE C57.104", "VERIFICAR", "Requiere muestra anterior.", "0.00")
    # ---------------- IEEE / Chile
    for nm, flav in (("IEEE C57", "IEEE"), ("Chile NCh-SEC", "CL")):
        if flav == "IEEE":
            nr = b.norm(nm, "IEEE C57.104-2008 — Guía de interpretación de gases disueltos (Condiciones 1 a 4)",
                        "Tabla 1: concentraciones por gas y TDCG; Tabla 3: tasa de generación. La edición 2019 usa percentiles por edad/estado: cargue sus valores en la tabla si aplica esa edición.")
            cl = "IEEE C57.104-2008 Tabla 1 / Tabla 3"
        else:
            nr = b.norm(nm, "Chile — DGA", "Chile no cuenta con norma NCh de DGA: los propietarios aplican IEEE C57.104 / IEC 60599. Se usan por defecto los límites IEEE C57.104-2008; ajuste a la especificación del propietario.")
            cl = "IEEE C57.104-2008 (adoptada por práctica)"
        rate_check(nr, cl, "VERIFICAR")
        ws = nr.ws
        for col, w in zip("OPQRS", [12, 12, 12, 12, 12]):
            ws.column_dimensions[col].width = w
        ws["O3"].value = "IEEE C57.104-2008 Tabla 1 — límites superiores de cada condición (µL/L) — VERIFICAR"; ws["O3"].font = F_BOLD
        for i, h in enumerate(["Gas", "Cond. 1 (≤)", "Cond. 2 (≤)", "Cond. 3 (≤)"]):
            cc = ws.cell(4, 15 + i, h); cc.font = F_HDR; cc.fill = FILL_HDR; cc.alignment = CENTER
        lim = {"H2": (100, 700, 1800), "CH4": (120, 400, 1000), "C2H6": (65, 100, 150), "C2H4": (50, 100, 200), "C2H2": (1, 9, 35), "CO": (350, 570, 1400), "CO2": (2500, 4000, 10000), "TDCG": (720, 1920, 4630)}
        tab = {}
        for i, k in enumerate(gk + ["TDCG"]):
            rr = 5 + i
            put(ws, f"O{rr}", k, "calc")
            for j in range(3):
                put(ws, f"{'PQR'[j]}{rr}", lim[k][j], "crit", "#,##0")
            tab[k] = rr
        ws.cell(5 + len(lim) + 1, 15, "Cond. 4: valores superiores a la columna Cond. 3.").font = F_NOTE
        ws.cell(5 + len(lim) + 2, 15, "C2H2: la edición 1991 usaba 35/50/80 µL/L.").font = F_NOTE
        gas_checks(nr, cl, "VERIFICAR", tab, ("P", "Q"), "ieee")
        nr.sec("TDCG Y TASA DE GENERACIÓN")
        nr.check("Tasa de generación de TDCG [µL/L/día]", "Entre muestras", f'={n["tasa"]}', None, "gradeL", f"={nr.p['rg1']}", f"={nr.p['rg2']}", "≤ normal: CUMPLE; ≤ vigilancia: OBSERVAR; mayor: NO CUMPLE", cl, "VERIFICAR", "Requiere muestra anterior.", "0.00")
        fault_checks(nr, cl, "VERIFICAR")
    finalize(b, path)

# ======================================================================
# 14  ACEITE AISLANTE (FÍSICO-QUÍMICO)
# ======================================================================
def t14(path):
    b = Book("14", "ENSAYO 14 — ACEITE AISLANTE: RIGIDEZ DIELÉCTRICA, HUMEDAD, ACIDEZ, IFT, tan δ",
             "Clasifica el estado del aceite mineral en servicio (bueno / regular / malo) según IEC 60422 y verifica los límites de IEEE C57.106 por clase de tensión.",
             ["4) Ingrese los resultados de laboratorio. La categoría de tensión se toma de la tensión Um de AT (hoja Datos).",
              "5) Los límites IEC 60422 / IEEE C57.106 están transcritos de memoria (fuente secundaria): confirme contra la edición vigente."])
    b.norm_names = ["IEC 60422", "IEEE C57.106", "Chile NCh-SEC"]
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. RESULTADOS DE LABORATORIO")
    b.kv("f_m", "Fecha de toma de muestra", "", datetime.date(2026, 9, 20), "dd-mm-yyyy")
    b.kv("t_m", "Temperatura del aceite al muestrear", "°C", 45.0, "0.0")
    b.kv("bdv", "Rigidez dieléctrica (IEC 60156, 2,5 mm)", "kV", 68.0, "0.0")
    b.kv("d1816a", "Rigidez dieléctrica ASTM D1816 (1 mm)", "kV", 32.0, "0.0")
    b.kv("d1816b", "Rigidez dieléctrica ASTM D1816 (2 mm)", "kV", 58.0, "0.0")
    b.kv("agua", "Contenido de agua (Karl Fischer)", "mg/kg", 9.0, "0.0")
    b.kv("acid", "Índice de acidez", "mg KOH/g", 0.03, "0.000")
    b.kv("ift", "Tensión interfacial (IFT)", "mN/m", 37.0, "0.0")
    b.kv("tand90", "Factor de disipación tan δ a 90 °C (IEC 60247)", "%", 0.05, "0.000")
    b.kv("pf25", "Factor de potencia del aceite a 25 °C (ASTM D924)", "%", 0.05, "0.000")
    b.kv("pcb", "Contenido de PCB", "mg/kg", 1.0, "0.0")
    b.sec("3. CÁLCULOS")
    b.kv("ws", "Solubilidad de agua en aceite mineral a la T de muestreo", "mg/kg", f'=10^(7.0895-1567/({n["t_m"]}+273))', "0.0", calc=True, note="Oommen: log10(Ws) = 7,0895 − 1567/(T+273). Aproximación para aceite mineral.")
    b.kv("rs", "Saturación relativa del agua", "%", f'=IF({n["agua"]}="","",{n["agua"]}/{n["ws"]}*100)', "0.0", calc=True)
    b.kv("cat_iec", "Categoría IEC 60422 (1: Um>170 · 2: 72,5<Um≤170 · 3: Um≤72,5)", "", f'=IF({n["um_at"]}>170,1,IF({n["um_at"]}>72.5,2,3))', "0", calc=True)
    b.kv("cat_ieee", "Categoría IEEE (1: ≤69 kV · 2: >69 a <230 kV · 3: ≥230 kV)", "", f'=IF({n["um_at"]}<=72.5,1,IF({n["um_at"]}<245,2,3))', "0", calc=True)

    # ---- IEC 60422
    nr = b.norm("IEC 60422", "IEC 60422:2013 — Aceites minerales en equipos eléctricos (límites recomendados en servicio)",
                "Clasificación bueno / regular / malo según la tensión del equipo. Rigidez: IEC 60156; agua: IEC 60814; acidez: IEC 62021; tan δ: IEC 60247; IFT: ISO 6295.")
    cat = n["cat_iec"]
    ws = nr.ws
    for col, w in zip("OPQRSTU", [28, 8, 8, 8, 8, 8, 8]):
        ws.column_dimensions[col].width = w
    ws["O3"].value = "IEC 60422 Tabla 2 — límites (bueno / regular) por categoría [VERIFICAR]"; ws["O3"].font = F_BOLD
    for i, h in enumerate(["Parámetro", "C1 bueno", "C1 regular", "C2 bueno", "C2 regular", "C3 bueno", "C3 regular"]):
        cc = ws.cell(4, 15 + i, h); cc.font = F_HDR; cc.fill = FILL_HDR; cc.alignment = CENTER
    tbl = [("Rigidez dieléctrica [kV] (≥)", 60, 50, 50, 40, 40, 30), ("Agua [mg/kg] (≤)", 10, 15, 15, 20, 20, 30), ("Acidez [mg KOH/g] (≤)", 0.10, 0.20, 0.10, 0.20, 0.10, 0.20),
           ("IFT [mN/m] (≥)", 28, 22, 28, 22, 28, 22), ("tan δ 90 °C [%] (≤)", 0.10, 0.20, 0.10, 0.20, 0.10, 0.20)]
    trow = {}
    for i, t in enumerate(tbl):
        rr = 5 + i
        put(ws, f"O{rr}", t[0], "calc")
        for j in range(6):
            put(ws, f"{L(16+j)}{rr}", t[1 + j], "crit", "0.00")
        trow[i] = rr
    sel = lambda rr, g: f"=INDEX($P${rr}:$U${rr},1,2*{cat}-{1 if g=='good' else 0})"
    nr.sec("CLASIFICACIÓN DEL ACEITE (bueno = CUMPLE · regular = OBSERVAR · malo = NO CUMPLE)")
    ver = "VERIFICAR"
    cl = "IEC 60422:2013 Tabla 2"
    nr.check("Rigidez dieléctrica IEC 60156 [kV]", "Aceite en servicio", f"={n['bdv']}", None, "gradeH", sel(trow[0], "good"), sel(trow[0], "fair"), "≥ bueno: CUMPLE; ≥ regular: OBSERVAR; menor: NO CUMPLE", cl, ver, "", "0.0")
    nr.check("Contenido de agua [mg/kg]", "Aceite en servicio", f"={n['agua']}", None, "gradeL", sel(trow[1], "good"), sel(trow[1], "fair"), "≤ bueno: CUMPLE; ≤ regular: OBSERVAR; mayor: NO CUMPLE", cl, ver, '="Saturación relativa: "&TEXT(Datos!' + n["rs"].split("!")[1] + ',"0.0")&" %"', "0.0")
    nr.check("Índice de acidez [mg KOH/g]", "Aceite en servicio", f"={n['acid']}", None, "gradeL", sel(trow[2], "good"), sel(trow[2], "fair"), "≤ bueno: CUMPLE; ≤ regular: OBSERVAR; mayor: NO CUMPLE", cl, ver, "", "0.000")
    nr.check("Tensión interfacial IFT [mN/m]", "Aceite en servicio", f"={n['ift']}", None, "gradeH", sel(trow[3], "good"), sel(trow[3], "fair"), "≥ bueno: CUMPLE; ≥ regular: OBSERVAR; menor: NO CUMPLE", cl, ver, "", "0.0")
    nr.check("Factor de disipación tan δ 90 °C [%]", "Aceite en servicio", f"={n['tand90']}", None, "gradeL", sel(trow[4], "good"), sel(trow[4], "fair"), "≤ bueno: CUMPLE; ≤ regular: OBSERVAR; mayor: NO CUMPLE", cl, ver, "", "0.000")

    # ---- IEEE C57.106
    nr = b.norm("IEEE C57.106", "IEEE C57.106 — Aceite aislante en servicio (límites por clase de tensión)",
                "Límites mínimos/máximos aceptables por clase de tensión. Los valores pueden variar según la edición (2002 / 2015): VERIFICAR.")
    cat = n["cat_ieee"]
    ws = nr.ws
    for col, w in zip("OPQR", [34, 10, 10, 10]):
        ws.column_dimensions[col].width = w
    ws["O3"].value = "IEEE C57.106 — límites por clase de tensión [VERIFICAR]"; ws["O3"].font = F_BOLD
    for i, h in enumerate(["Parámetro", "≤69 kV", ">69 a <230 kV", "≥230 kV"]):
        cc = ws.cell(4, 15 + i, h); cc.font = F_HDR; cc.fill = FILL_HDR; cc.alignment = CENTER
    tb2 = [("Rigidez ASTM D1816 1 mm [kV] (≥)", 23, 28, 30), ("Rigidez ASTM D1816 2 mm [kV] (≥)", 40, 47, 50), ("Agua [mg/kg] (≤)", 35, 25, 20),
           ("Acidez [mg KOH/g] (≤)", 0.20, 0.20, 0.20), ("IFT [mN/m] (≥)", 25, 25, 25), ("Factor de potencia 25 °C [%] (≤)", 0.5, 0.5, 0.5)]
    t2 = {}
    for i, t in enumerate(tb2):
        rr = 5 + i
        put(ws, f"O{rr}", t[0], "calc")
        for j in range(3):
            put(ws, f"{L(16+j)}{rr}", t[1 + j], "crit", "0.00")
        t2[i] = rr
    pick = lambda i: f"=INDEX($P${t2[i]}:$R${t2[i]},1,{cat})"
    nr.sec("LÍMITES DE ACEPTACIÓN (CUMPLE / NO CUMPLE)")
    cl = "IEEE C57.106 Tabla (límites en servicio)"
    nr.check("Rigidez ASTM D1816 1 mm [kV]", "Aceite en servicio", f"={n['d1816a']}", None, "rng", pick(0), None, "≥ mínimo", cl, ver, "", "0.0")
    nr.check("Rigidez ASTM D1816 2 mm [kV]", "Aceite en servicio", f"={n['d1816b']}", None, "rng", pick(1), None, "≥ mínimo", cl, ver, "", "0.0")
    nr.check("Contenido de agua [mg/kg]", "Aceite en servicio", f"={n['agua']}", None, "rng", None, pick(2), "≤ máximo", cl, ver, "Límite referido a la temperatura de muestreo; verifique su procedimiento.", "0.0")
    nr.check("Índice de acidez [mg KOH/g]", "Aceite en servicio", f"={n['acid']}", None, "rng", None, pick(3), "≤ máximo", cl, ver, "", "0.000")
    nr.check("Tensión interfacial IFT [mN/m]", "Aceite en servicio", f"={n['ift']}", None, "rng", pick(4), None, "≥ mínimo", cl, ver, "", "0.0")
    nr.check("Factor de potencia 25 °C [%]", "Aceite en servicio", f"={n['pf25']}", None, "rng", None, pick(5), "≤ máximo", cl, ver, "", "0.000")

    # ---- Chile
    nr = b.norm("Chile NCh-SEC", "Chile — Aceite aislante: criterio de operación y PCB",
                "Sin norma NCh de límites en servicio identificada: se usa IEC 60422 (categoría por Um) y se agrega el control de PCB. Ajuste a la especificación del propietario.")
    nr.param("pcb_ok", "PCB — 'libre' (≤) [mg/kg]", 2, "0.0", "Práctica internacional: < 2 mg/kg (libre de PCB). VERIFICAR.")
    nr.param("pcb_max", "PCB — máximo admisible (≤) [mg/kg]", 50, "0.0", "50 mg/kg: umbral de equipos contaminados (Convenio de Estocolmo). VERIFICAR legislación vigente.")
    nr.sec("CLASIFICACIÓN DEL ACEITE (criterio IEC 60422 por defecto)")
    for key, label, fmt in (("bdv", "Rigidez dieléctrica IEC 60156 [kV]", "0.0"), ("agua", "Contenido de agua [mg/kg]", "0.0"), ("acid", "Índice de acidez [mg KOH/g]", "0.000"),
                            ("ift", "Tensión interfacial IFT [mN/m]", "0.0"), ("tand90", "Factor de disipación tan δ 90 °C [%]", "0.000")):
        idx = {"bdv": 0, "agua": 1, "acid": 2, "ift": 3, "tand90": 4}[key]
        kind = "gradeH" if key in ("bdv", "ift") else "gradeL"
        sel2 = lambda rr, g: f"=INDEX('IEC 60422'!$P${rr}:$U${rr},1,2*{n['cat_iec']}-{1 if g=='good' else 0})"
        nr.check(label, "Aceite en servicio", f"={n[key]}", None, kind, sel2(trow[idx], "good"), sel2(trow[idx], "fair"), "Según IEC 60422 (ver hoja IEC)", CL_TXT + " / IEC 60422", ver, "", fmt)
    nr.sec("CONTENIDO DE PCB")
    nr.check("PCB [mg/kg]", "Aceite en servicio", f"={n['pcb']}", None, "gradeL", f"={nr.p['pcb_ok']}", f"={nr.p['pcb_max']}", "≤ 'libre': CUMPLE; ≤ máximo: OBSERVAR; mayor: NO CUMPLE", "Convenio de Estocolmo / normativa nacional de PCB", ver, "", "0.0")
    finalize(b, path)

# ======================================================================
# 15  CORRIENTE DE EXCITACIÓN A BAJA TENSIÓN (CAMPO)
# ======================================================================
def t15(path):
    b = Book("15", "ENSAYO 15 — CORRIENTE DE EXCITACIÓN A BAJA TENSIÓN (ENSAYO DE CAMPO)",
             "Evalúa el patrón de corriente de excitación entre fases (núcleo de 3 columnas) y la desviación respecto de los valores de fábrica en cada posición de tap. "
             "Detecta cortocircuitos entre espiras, problemas de núcleo y de cambiador de tomas.",
             ["4) Aplique la misma tensión de ensayo en cada fase (típico 2–10 kV) y registre la corriente en mA por fase y por tap.",
              "5) Los criterios del patrón entre fases son de práctica (Doble / IEEE C57.152) y deben ajustarse según el tipo de núcleo."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. CONDICIONES DE ENSAYO")
    b.kv("nucleo", "Tipo de núcleo", "", "3 columnas", dv=["3 columnas", "5 columnas", "Acorazado", "Monofásico"])
    b.kv("v_ens", "Tensión de ensayo aplicada", "kV", 10.0, "0.0")
    b.sec("3. CORRIENTES POR POSICIÓN DE TAP [mA]")
    r = b.row
    table_header(d, r, ["Tap N°", "Fase 1 (A) [mA]", "Fase 2 (B) [mA]", "Fase 3 (C) [mA]", "Fábrica fase 1 [mA]", "Fábrica fase 2 [mA]", "Fábrica fase 3 [mA]",
                        "|F1−F3| / prom(F1,F3) [%]", "F2 / prom(F1,F3) [%]", "Desv. máx. vs fábrica [%]"], 52)
    r0 = r + 1
    NT = 17
    for i in range(33):
        rr = r0 + i
        if i < NT:
            put(d, f"A{rr}", i + 1, "in", "0")
            base = 42.0 + 0.8 * (i - 8)
            for col, v in zip("BCD", (base * 1.00, base * 0.62, base * 1.03)):
                put(d, f"{col}{rr}", round(v, 2), "in", "0.00")
            for col, v in zip("EFG", (base * 1.01, base * 0.61, base * 1.02)):
                put(d, f"{col}{rr}", round(v, 2), "in", "0.00")
        else:
            for col in "ABCDEFG":
                put(d, f"{col}{rr}", None, "in", "0.00")
        put(d, f"H{rr}", f'=IF(COUNT(B{rr},D{rr})<2,"",ABS(B{rr}-D{rr})/AVERAGE(B{rr},D{rr})*100)', "calc", "0.0")
        put(d, f"I{rr}", f'=IF(COUNT(B{rr}:D{rr})<3,"",C{rr}/AVERAGE(B{rr},D{rr})*100)', "calc", "0.0")
        put(d, f"J{rr}", f'=IF(OR(COUNT(B{rr}:D{rr})<3,COUNT(E{rr}:G{rr})<3),"",MAX(ABS((B{rr}-E{rr})/E{rr}),ABS((C{rr}-F{rr})/F{rr}),ABS((D{rr}-G{rr})/G{rr}))*100)', "calc", "0.0")
    b.row = r0 + 34

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076 — Corriente de excitación a baja tensión",
                        "IEC 60076-1 mide la corriente de vacío a tensión nominal en fábrica (ensayo 03). El ensayo de campo a baja tensión no tiene criterio IEC: se muestran valores informativos y criterios de práctica editables.")
            cl = "IEC 60076-1 (sin criterio de campo)"
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.152 — Corriente de excitación (ensayo de campo)",
                        "Patrón esperado en núcleo de 3 columnas: dos fases exteriores similares y la central menor. Comparar con fábrica y entre tomas.")
            cl = "IEEE C57.152 (guía de campo)"
        else:
            nr = b.norm(nm, "Chile — Corriente de excitación a baja tensión",
                        "Sin norma NCh específica: se aplican los criterios de práctica de IEEE C57.152 y la especificación del mandante.")
            cl = "Práctica / especificación del mandante"
        nr.param("sim", "Simetría fases exteriores — máx. |F1−F3| [%]", 10, "0.0", "Práctica (Doble): fases exteriores dentro de ~10 %. VERIFICAR.")
        nr.param("cen_lo", "Fase central / promedio exteriores — mínimo [%]", 40, "0", "Fase central típicamente menor (VERIFICAR según diseño del núcleo).")
        nr.param("cen_hi", "Fase central / promedio exteriores — máximo [%]", 95, "0")
        nr.param("f_ok", "Desviación vs fábrica — 'bueno' (≤) [%]", 10, "0.0", "Práctica: > 10 % merece investigación. VERIFICAR.")
        nr.param("f_reg", "Desviación vs fábrica — 'regular' (≤) [%]", 20, "0.0")
        ver = "VERIFICAR"
        nr.sec("PATRÓN ENTRE FASES (solo núcleo de 3 columnas)")
        for i in range(33):
            rr = r0 + i
            pt = f'=IF(Datos!$B${rr}="","","Tap "&Datos!$A${rr})'
            e3 = f'Datos!$C${n["nucleo"].split("$")[-1]}="3 columnas"'
            e3 = f'{n["nucleo"]}="3 columnas"'
            if flavor == "IEC":
                nr.check("Simetría fases exteriores [%]", pt, f'=Datos!$H${rr}', None, "info", None, None, "Informativo", cl, ver, "", "0.0")
            else:
                nr.check("Simetría fases exteriores [%]", pt, f'=IF({e3},Datos!$H${rr},"")', None, "rng", None, f"={nr.p['sim']}", "|F1−F3| ≤ límite", cl, ver, "", "0.0")
                nr.check("Fase central / prom. exteriores [%]", pt, f'=IF({e3},Datos!$I${rr},"")', None, "rng", f"={nr.p['cen_lo']}", f"={nr.p['cen_hi']}", "Dentro del rango", cl, ver, "", "0.0")
        nr.sec("COMPARACIÓN CON VALORES DE FÁBRICA")
        for i in range(33):
            rr = r0 + i
            pt = f'=IF(Datos!$J${rr}="","","Tap "&Datos!$A${rr})'
            if flavor == "IEC":
                nr.check("Desviación máx. vs fábrica [%]", pt, f"=Datos!$J${rr}", None, "info", None, None, "Informativo", cl, ver, "", "0.0")
            else:
                nr.check("Desviación máx. vs fábrica [%]", pt, f"=Datos!$J${rr}", None, "gradeL", f"={nr.p['f_ok']}", f"={nr.p['f_reg']}", "≤ bueno: CUMPLE; ≤ regular: OBSERVAR; mayor: NO CUMPLE", cl, ver, "", "0.0")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 16  IMPEDANCIA DE SECUENCIA CERO
# ======================================================================
def t16(path):
    b = Book("16", "ENSAYO 16 — IMPEDANCIA DE SECUENCIA CERO",
             "Calcula la impedancia homopolar (Ω y %) a partir de la tensión monofásica aplicada con las tres fases en paralelo y la compara con el valor garantizado.",
             ["4) Alimente los tres terminales de línea del devanado conectados entre sí contra el neutro, con los demás devanados abiertos o conectados según el grupo (indique en notas).",
              "5) Ingrese el valor garantizado/calculado de diseño para cada devanado. Tolerancia: según contrato (IEC la deja a convenir; valor por defecto editable)."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. MEDICIONES")
    r = b.row
    table_header(d, r, ["Devanado alimentado", "Un línea [kV]", "V aplicada [V]", "I total [A]", "Z0 = 3·V/I [Ω]", "Z base = Un²/Sn [Ω]", "Z0 [%]", "Z0 garantizada [%]", "Notas de conexión"], 45)
    rows = [("AT (neutro accesible)", f'={n["un_at"]}', 260.0, 20.4, 9.5, "Terciario/BT delta cerrado"), ("BT (si tiene neutro)", f'={n["un_bt"]}', None, None, None, "")]
    z0 = r + 1
    for i, (nm_, un, v, ii, zg, nt) in enumerate(rows):
        rr = z0 + i
        put(d, f"A{rr}", nm_, "label")
        put(d, f"B{rr}", un, "calc", "0.000")
        put(d, f"C{rr}", v, "in", "0.0"); put(d, f"D{rr}", ii, "in", "0.00")
        put(d, f"E{rr}", f'=IF(OR(C{rr}="",D{rr}="",D{rr}=0),"",3*C{rr}/D{rr})', "calc", "0.000")
        put(d, f"F{rr}", f'=B{rr}^2/({n["sn"]}/1000)', "calc", "0.00")
        put(d, f"G{rr}", f'=IF(E{rr}="","",E{rr}/F{rr}*100)', "calc", "0.00")
        put(d, f"H{rr}", zg, "in", "0.00")
        put(d, f"I{rr}", nt, "in")
    b.row = z0 + 4

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076-1 — Impedancia de secuencia cero",
                        "Ensayo: cl. 11.6. La tolerancia se acuerda entre fabricante y comprador; el valor por defecto es referencial.")
            cl = "IEC 60076-1 cl. 11.6 / cl. 10"
            nr.param("tol", "Tolerancia Z0 (±%)", 30, "0.0", "TENTATIVO: tolerancia a convenir. Reemplace por la del contrato.")
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.90 — Impedancia de secuencia cero", "Ensayo: C57.12.90 (impedancia de secuencia cero). Sin tolerancia normativa: se acuerda por contrato.")
            cl = "IEEE C57.12.90"
            nr.param("tol", "Tolerancia Z0 (±%)", 30, "0.0", "TENTATIVO: sin valor normativo. Reemplace por la del contrato.")
        else:
            nr = b.norm(nm, "Chile — Impedancia de secuencia cero", "Criterio por defecto IEC 60076-1 (NCh 2). Ajuste a la especificación del mandante.")
            cl = CL_TXT
            nr.param("tol", "Tolerancia Z0 (±%)", 30, "0.0", "TENTATIVO.")
        nr.sec("IMPEDANCIA HOMOPOLAR")
        for i in range(2):
            rr = z0 + i
            pt = f'=IF(Datos!$E${rr}="","",Datos!$A${rr})'
            nr.check("Z0 [%] vs garantizada", pt, f"=Datos!$G${rr}", f'=IF(Datos!$H${rr}="","",Datos!$H${rr})', "dev", f"=-{nr.p['tol']}", f"={nr.p['tol']}", "|Desv.| ≤ tolerancia acordada", cl, "VERIFICAR", "", "0.00")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)
