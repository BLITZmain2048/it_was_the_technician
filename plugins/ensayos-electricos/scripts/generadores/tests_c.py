# -*- coding: utf-8 -*-
from xl_lib import *
from tests_a import table_header, CL_TXT

IEC_LEVELS = [  # Um, AC options (3), LI options (4)
    (3.6, [10], [20, 40]), (7.2, [20], [40, 60]), (12, [28], [60, 75]), (17.5, [38], [75, 95]),
    (24, [50], [95, 125, 145]), (36, [70], [145, 170]), (52, [95], [250]), (72.5, [140], [325]),
    (123, [185, 230], [450, 550]), (145, [230, 275], [550, 650]), (170, [275, 325], [650, 750]),
    (245, [360, 395, 460], [850, 950, 1050])]
IEEE_LEVELS = [  # clase kV, LF, BIL options (3)
    (1.2, 10, [30]), (2.5, 15, [45]), (5, 19, [60]), (8.7, 26, [75]), (15, 34, [95, 110]), (25, 50, [125, 150]),
    (34.5, 70, [150, 200]), (46, 95, [200, 250]), (69, 140, [250, 350]), (92, 185, [350, 450]), (115, 230, [450, 550]),
    (138, 275, [550, 650]), (161, 325, [650, 750]), (196, 395, [750, 825, 900]), (230, 460, [825, 900, 1050])]


def level_table(nr, flavor):
    """Escribe tabla de niveles de aislación a la derecha (col O). Devuelve rangos."""
    ws = nr.ws
    for col, w in zip("OPQRSTUV", [10, 9, 9, 9, 9, 9, 9, 9]):
        ws.column_dimensions[col].width = w
    ws["O3"].value = ("TABLA DE NIVELES DE AISLACIÓN — IEC 60076-3 (Um → AC / LI) [VERIFICAR]" if flavor != "IEEE"
                      else "TABLA DE NIVELES DE AISLACIÓN — IEEE C57.12.00 Tabla 4 (clase → LF / BIL) [VERIFICAR]")
    ws["O3"].font = F_BOLD
    hdr = (["Um [kV]", "AC 1", "AC 2", "AC 3", "LI 1", "LI 2", "LI 3", "LI 4"] if flavor != "IEEE"
           else ["Clase [kV]", "LF [kV]", "BIL 1", "BIL 2", "BIL 3", "", "", ""])
    for i, h in enumerate(hdr):
        c = ws.cell(4, 15 + i, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER
    r = 5
    rows = IEC_LEVELS if flavor != "IEEE" else IEEE_LEVELS
    for item in rows:
        if flavor != "IEEE":
            um, ac, li = item
            vals = [um] + ac + [None] * (3 - len(ac)) + li + [None] * (4 - len(li))
        else:
            cl_, lf, bil = item
            vals = [cl_, lf] + bil + [None] * (3 - len(bil)) + [None] * 3
        for i, v in enumerate(vals):
            put(ws, f"{L(15+i)}{r}", v, "crit", "0.0" if i == 0 else "0")
        r += 1
    ws.cell(r, 15, "Para Um > 245 kV ingrese los valores de su especificación.").font = F_NOTE
    return dict(first=5, last=r - 1)


def member_formula(flavor, val, key, lt):
    """Fórmula: ¿el valor 'val' está en la fila 'key' de la tabla? (columnas AC o LI)."""
    f, l = lt["first"], lt["last"]
    if flavor != "IEEE":
        cols = {"ac": ("P", "R"), "li": ("S", "V")}[key_kind(key)]
    else:
        cols = {"ac": ("P", "P"), "li": ("Q", "S")}[key_kind(key)]
    return (f'=IFERROR(IF({val}="","",IF(COUNTIF(INDEX($' + cols[0] + f'${f}:$' + cols[1] + f'${l},MATCH({key},$O${f}:$O${l},0),0),{val})>0,"Sí","No")),"No tabulado")')


def key_kind(k):
    return "ac"  # placeholder, reemplazado abajo

# ----------------------------------------------------------------------
def _member(flavor, val, keyref, lt, kind):
    f, l = lt["first"], lt["last"]
    if flavor != "IEEE":
        a, z = ("P", "R") if kind == "ac" else ("S", "V")
    else:
        a, z = ("P", "P") if kind == "ac" else ("Q", "S")
    return (f'=IFERROR(IF({val}="","",IF(COUNTIF(INDEX($' + a + f'${f}:$' + z + f'${l},MATCH({keyref},$O${f}:$O${l},0),0),{val})>0,"Sí","No")),"No tabulado")')


# ======================================================================
# 06  FACTOR DE POTENCIA / TAN δ Y CAPACITANCIA
# ======================================================================
def t06(path):
    b = Book("06", "ENSAYO 06 — FACTOR DE POTENCIA / TAN δ Y CAPACITANCIA DE AISLACIÓN",
             "Corrige el factor de potencia de aislación (o tan δ) a 20 °C, calcula la variación de capacitancia respecto de fábrica o ensayo previo y clasifica el estado de la aislación.",
             ["4) Ingrese por configuración (CH, CL, CHL) la tensión de prueba, temperatura del aceite, capacitancia y FP o tan δ medidos.",
              "5) La corrección de temperatura usa K = exp(a·(20−T)); el coeficiente 'a' por defecto es aproximado: reemplácelo por el de su tabla de corrección (IEEE C57.12.90 / Doble)."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. PARÁMETROS")
    b.kv("tipo", "Magnitud medida por el instrumento", "", "FP (cos φ)", dv=["FP (cos φ)", "tan δ"])
    b.kv("th_base", "Temperatura base de corrección", "°C", 20, "0")
    b.kv("a_t", "Coeficiente de corrección por temperatura 'a'", "1/°C", 0.0285, "0.0000", note="Aproximación exponencial. VERIFICAR / reemplazar por tabla del fabricante del equipo de ensayo.")
    b.sec("3. MEDICIONES")
    r = b.row
    table_header(d, r, ["Configuración", "Tensión de prueba [kV]", "Temp. aceite [°C]", "Capacitancia medida [pF]", "FP o tan δ medido [%]",
                        "Capacitancia fábrica / previa [pF]", "Desv. capacitancia [%]", "FP equivalente [%]", "FP corregido a θ base [%]"], 52)
    cfg = [("CH (AT – tierra)", 10, 36, 9820, 0.28, 9790), ("CL (BT – tierra)", 10, 36, 14210, 0.31, 14180),
           ("CHL (AT – BT)", 10, 36, 7340, 0.26, 7330), ("", None, None, None, None, None), ("", None, None, None, None, None), ("", None, None, None, None, None)]
    r0 = r + 1
    for i, c in enumerate(cfg):
        rr = r0 + i
        put(d, f"A{rr}", c[0] or None, "in")
        put(d, f"B{rr}", c[1], "in", "0.0"); put(d, f"C{rr}", c[2], "in", "0.0"); put(d, f"D{rr}", c[3], "in", "#,##0.0")
        put(d, f"E{rr}", c[4], "in", "0.000"); put(d, f"F{rr}", c[5], "in", "#,##0.0")
        put(d, f"G{rr}", f'=IF(OR(D{rr}="",F{rr}=""),"",(D{rr}-F{rr})/F{rr}*100)', "calc", "0.00")
        put(d, f"H{rr}", f'=IF(E{rr}="","",IF({n["tipo"]}="tan δ",E{rr}/SQRT(1+(E{rr}/100)^2),E{rr}))', "calc", "0.000")
        put(d, f"I{rr}", f'=IF(OR(H{rr}="",C{rr}=""),"",H{rr}*EXP({n["a_t"]}*({n["th_base"]}-C{rr})))', "calc", "0.000")
    NC = len(cfg)
    b.row = r0 + NC + 1

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076 — Factor de potencia / tan δ y capacitancia",
                        "IEC 60076-1/-3 no establece límites de tan δ para aceptación de transformadores de potencia: se muestran valores corregidos (informativos) y límites de práctica editables.")
            cl = "IEC 60076 (sin criterio numérico)"
            nr.param("fp_ok", "FP@20 °C — límite 'bueno' [%]", None, "0.00", "Sin valor normativo. Ingrese el de su especificación.")
            nr.param("fp_reg", "FP@20 °C — límite 'regular' [%]", None, "0.00")
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.90 / C57.152 — Factor de potencia y capacitancia",
                        "IEEE C57.152: valores de referencia en campo. Transformador nuevo en aceite: FP@20 °C ≤ 0,5 %. Variación de capacitancia vs fábrica: evaluar tendencia.")
            cl = "IEEE C57.152 (guía de campo)"
            nr.param("fp_ok", "FP@20 °C — límite 'bueno' [%]", 0.5, "0.00", "Guía MINEM (Perú) 6.1.5: nuevo ≤ 0,50 %.")
            nr.param("fp_reg", "FP@20 °C — límite 'regular' [%]", 1.0, "0.00", "0,5–1,0 % aceptable en servicio; > 1,0 % investigar (guía MINEM).")
        else:
            nr = b.norm(nm, "Chile — Factor de potencia / tan δ y capacitancia",
                        "Sin norma NCh específica identificada para criterio de aceptación: se aplican valores de práctica y especificación del mandante.")
            cl = "Especificación del mandante / práctica"
            nr.param("fp_ok", "FP@20 °C — límite 'bueno' [%]", 0.5, "0.00")
            nr.param("fp_reg", "FP@20 °C — límite 'regular' [%]", 1.0, "0.00")
        nr.param("c_ok", "Variación de capacitancia — 'bueno' (±%)", 2, "0.0", "Práctica: variaciones > 3–5 % sugieren deformación o contaminación. VERIFICAR.")
        nr.param("c_reg", "Variación de capacitancia — 'regular' (±%)", 5, "0.0")
        nr.sec("FACTOR DE POTENCIA / TAN δ")
        for i in range(NC):
            rr = r0 + i
            pt = f'=IF(Datos!$A${rr}="","",Datos!$A${rr})'
            if flavor == "IEC":
                nr.check("FP corregido a 20 °C [%]", pt, f"=Datos!$I${rr}", None, "info", None, None, "Informativo", cl, "VERIFICAR", "", "0.000")
            else:
                nr.check("FP corregido a 20 °C [%]", pt, f"=Datos!$I${rr}", None, "gradeL", f"={nr.p['fp_ok']}", f"={nr.p['fp_reg']}",
                         "≤ 'bueno': CUMPLE; ≤ 'regular': OBSERVAR; mayor: NO CUMPLE", cl, "CONTRASTADO" if flavor == "IEEE" else "VERIFICAR", "", "0.000")
        nr.sec("CAPACITANCIA — VARIACIÓN RESPECTO DE FÁBRICA / ENSAYO PREVIO")
        for i in range(NC):
            rr = r0 + i
            pt = f'=IF(Datos!$A${rr}="","",Datos!$A${rr})'
            nr.check("|Variación de capacitancia| [%]", pt, f'=IF(Datos!$G${rr}="","",ABS(Datos!$G${rr}))', None, "gradeL", f"={nr.p['c_ok']}", f"={nr.p['c_reg']}",
                     "≤ 'bueno': CUMPLE; ≤ 'regular': OBSERVAR; mayor: NO CUMPLE", cl, "VERIFICAR", "Se evalúa solo si ingresó el valor de fábrica/previo.", "0.00")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 07  TENSIÓN APLICADA E INDUCIDA
# ======================================================================
def t07(path):
    b = Book("07", "ENSAYO 07 — TENSIÓN APLICADA (FUENTE SEPARADA) E INDUCIDA",
             "Verifica que los niveles de ensayo dieléctrico a frecuencia industrial especificados correspondan a un nivel normalizado, que la tensión, frecuencia y duración alcanzadas "
             "cumplan lo exigido y que no haya habido descarga disruptiva.",
             ["4) Ingrese el nivel AC de placa (Ud) de cada devanado y los valores realmente alcanzados en el ensayo.",
              "5) La duración mínima del ensayo inducido se calcula según la frecuencia de ensayo (IEC: 120·fn/ft, mín. 15 s; IEEE: 7200 ciclos).",
              "6) Las tablas de niveles (a la derecha en cada hoja normativa) están transcritas de memoria: verifíquelas con su copia oficial."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. ENSAYO DE TENSIÓN APLICADA (FUENTE SEPARADA)")
    r = b.row
    table_header(d, r, ["Devanado", "Ud especificado (placa) [kV]", "Um (IEC) [kV]", "Ud aplicado [kV]", "Frecuencia de ensayo [Hz]", "Duración [s]", "¿Descarga disruptiva?", "Clase de tensión (IEEE) [kV]"], 45)
    app = [("Devanado AT", 185, 123, 186, 50, 60, "No", 115), ("Devanado BT", 38, 17.5, 38.5, 50, 60, "No", 15), ("Devanado terciario / otro", None, None, None, None, None, None, None)]
    ap0 = r + 1
    for i, a in enumerate(app):
        rr = ap0 + i
        put(d, f"A{rr}", a[0], "label")
        put(d, f"B{rr}", a[1], "in", "0.0")
        put(d, f"C{rr}", a[2], "in", "0.0")
        for col, v in zip("DEF", a[3:6]):
            put(d, f"{col}{rr}", v, "in", "0.0")
        put(d, f"G{rr}", a[6], "in", align=CENTER)
        put(d, f"H{rr}", a[7], "in", "0.0")
    dv_list(d, f"G{ap0}:G{ap0+2}", ["No", "Sí"])
    b.row = ap0 + 4
    b.sec("3. ENSAYO DE TENSIÓN INDUCIDA (ACSD — corta duración)")
    r = b.row
    table_header(d, r, ["Terminal ensayado", "Ud especificado fase–tierra [kV]", "Um (IEC) [kV]", "U alcanzada fase–tierra [kV]", "Frecuencia de ensayo [Hz]", "Duración [s]", "¿Descarga disruptiva?", "Clase de tensión (IEEE) [kV]"], 45)
    ind = [("AT — fase 1", 185, 123, 186.5, 120, 60, "No", 115), ("AT — fase 2", 185, 123, 185.8, 120, 60, "No", 115), ("AT — fase 3", 185, 123, 186.0, 120, 60, "No", 115)]
    in0 = r + 1
    for i, a in enumerate(ind):
        rr = in0 + i
        put(d, f"A{rr}", a[0], "label")
        put(d, f"B{rr}", a[1], "in", "0.0"); put(d, f"C{rr}", a[2], "in", "0.0")
        for col, v in zip("DEF", a[3:6]):
            put(d, f"{col}{rr}", v, "in", "0.0")
        put(d, f"G{rr}", a[6], "in", align=CENTER)
        put(d, f"H{rr}", a[7], "in", "0.0")
    dv_list(d, f"G{in0}:G{in0+2}", ["No", "Sí"])
    b.row = in0 + 4
    fn = n["frec"]

    def build(nm, flavor):
        if flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Ensayos dieléctricos de baja frecuencia",
                        "Niveles: C57.12.00 Tabla 4 (por clase de tensión). Ensayo aplicado: 1 min. Inducido: 7200 ciclos (60 s a 120 Hz).")
            cl = "IEEE C57.12.00 Tabla 4 / C57.12.90"
            nr.param("tv", "Tolerancia de tensión alcanzada (±%)", 3, "0.0", "Tolerancia de medida/ajuste del ensayo. VERIFICAR.")
            nr.param("ta", "Duración mínima — aplicada [s]", 60, "0")
            nr.param("kc", "Ciclos del ensayo inducido", 7200, "0", "7200 ciclos (VERIFICAR).")
            nr.param("tmin", "Duración mínima absoluta del inducido [s]", 15, "0")
        else:
            nr = b.norm(nm, "IEC 60076-3 — Ensayos dieléctricos (tensión aplicada e inducida)" if flavor == "IEC" else "Chile — Ensayos dieléctricos (tensión aplicada e inducida)",
                        "Niveles normalizados: IEC 60076-3 Tabla 2. Aplicada: 60 s. Inducida: duración 120·fn/ft (mín. 15 s)." if flavor == "IEC" else
                        "Criterio por defecto: IEC 60076-3 (NCh 2). Ajuste a la especificación del mandante.")
            cl = "IEC 60076-3" if flavor == "IEC" else CL_TXT
            nr.param("tv", "Tolerancia de tensión alcanzada (±%)", 3, "0.0", "IEC 60060-1: ±3 % en la medición de tensión de ensayo. VERIFICAR.")
            nr.param("ta", "Duración mínima — aplicada [s]", 60, "0")
            nr.param("kc", "Constante de duración del inducido (120·fn/ft)", 120, "0", "t = 120·fn/ft, mín. 15 s (VERIFICAR).")
            nr.param("tmin", "Duración mínima absoluta del inducido [s]", 15, "0")
        lt = level_table(nr, flavor)
        ver = "VERIFICAR"
        kk = "clase" if flavor == "IEEE" else "um"
        # --- aplicada
        nr.sec("TENSIÓN APLICADA (fuente separada)")
        for i, a in enumerate(app):
            rr = ap0 + i
            pt = f'=IF(Datos!$D${rr}="","",Datos!$A${rr})'
            nr.check("Nivel especificado es normalizado", pt, _member(flavor, f"Datos!$B${rr}", ("Datos!$H$%d" if flavor == "IEEE" else "Datos!$C$%d") % rr, lt, "ac"), "Sí", "eq", None, None,
                     "Ud de placa debe figurar en la tabla para Um/clase", cl, ver, "", "@")
            nr.check("Tensión aplicada alcanzada vs especificada [%]", pt, f"=Datos!$D${rr}", f"=Datos!$B${rr}", "dev", f"=-{nr.p['tv']}", f"={nr.p['tv']}",
                     "|Desv.| ≤ tolerancia", cl, ver, "", "0.0")
            nr.check("Duración [s]", pt, f"=Datos!$F${rr}", f"={nr.p['ta']}", "rng", f"={nr.p['ta']}", None, "Duración ≥ mínima", cl, ver, "", "0")
            nr.check("Sin descarga disruptiva", pt, f'=IF(Datos!$D${rr}="","",Datos!$G${rr})', "No", "eq", None, None, "No debe producirse colapso de tensión ni descarga", cl, "CONTRASTADO", "", "@")
        # --- inducida
        nr.sec("TENSIÓN INDUCIDA (ACSD)")
        for i, a in enumerate(ind):
            rr = in0 + i
            pt = f'=IF(Datos!$D${rr}="","",Datos!$A${rr})'
            nr.check("Nivel especificado es normalizado", pt, _member(flavor, f"Datos!$B${rr}", ("Datos!$H$%d" if flavor == "IEEE" else "Datos!$C$%d") % rr, lt, "ac"), "Sí", "eq", None, None,
                     "Ud de placa debe figurar en la tabla para Um/clase", cl, ver, "", "@")
            nr.check("Tensión fase–tierra alcanzada vs especificada [%]", pt, f"=Datos!$D${rr}", f"=Datos!$B${rr}", "dev", f"=-{nr.p['tv']}", f"={nr.p['tv']}",
                     "|Desv.| ≤ tolerancia", cl, ver, "", "0.0")
            if flavor == "IEEE":
                treq = f'=IF(Datos!$E${rr}="","",MAX({nr.p["tmin"]},{nr.p["kc"]}/Datos!$E${rr}))'
            else:
                treq = f'=IF(Datos!$E${rr}="","",MAX({nr.p["tmin"]},{nr.p["kc"]}*{fn}/Datos!$E${rr}))'
            nr.check("Duración [s] (mín. calculada en col. G)", pt, f"=Datos!$F${rr}", None, "rng", treq, None, "Duración ≥ duración mínima según frecuencia de ensayo", cl, ver, "", "0.0")
            nr.check("Sin descarga disruptiva", pt, f'=IF(Datos!$D${rr}="","",Datos!$G${rr})', "No", "eq", None, None, "No debe producirse colapso de tensión ni descarga", cl, "CONTRASTADO", "", "@")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 08  IMPULSO ATMOSFÉRICO
# ======================================================================
def t08(path):
    b = Book("08", "ENSAYO 08 — IMPULSO ATMOSFÉRICO (ONDA PLENA, REDUCIDA Y CORTADA)",
             "Evalúa amplitud y forma de onda (T1, T2, sobreimpulso), tiempos de corte y la comparación de oscilogramas del ensayo de impulso por terminal.",
             ["4) Ingrese por terminal: nivel LI de placa y los valores medidos en las ondas reducida, plena y cortada.",
              "5) El criterio de aprobación principal es la comparación de oscilogramas (sin diferencias significativas entre onda reducida y plena): selecciónelo en la columna 'Oscilogramas'."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. MEDICIONES DEL ENSAYO DE IMPULSO")
    r = b.row
    table_header(d, r, ["Terminal", "LI especificado (placa) [kV]", "Um (IEC) [kV]", "Onda reducida Vp [kV]", "Onda plena Vp [kV]", "T1 (frente) [µs]", "T2 (cola) [µs]",
                        "Sobreimpulso [%]", "Onda cortada Vp [kV]", "Tiempo al corte Tc [µs]", "Oscilogramas reducida vs plena", "Clase de tensión (IEEE) [kV]"], 52)
    ter = [("AT — fase 1", 450, 123, 270, 449, 1.25, 52, 4.0, 497, 3.4, "CUMPLE"), ("AT — fase 2", 450, 123, 272, 451, 1.22, 51, 3.5, 495, 3.5, "CUMPLE"),
           ("AT — fase 3", 450, 123, 268, 447, 1.28, 53, 4.5, 496, 3.3, "CUMPLE"), ("BT — fase 1", 95, 17.5, 57, 94.5, 1.2, 50, 3.0, 104, 3.2, "CUMPLE"),
           ("BT — fase 2", None, None, None, None, None, None, None, None, None, None), ("BT — fase 3", None, None, None, None, None, None, None, None, None, None)]
    t0 = r + 1
    fm = ["0.0", "0.0", "0.0", "0.0", "0.00", "0.0", "0.0", "0.0", "0.00"]
    for i, a in enumerate(ter):
        rr = t0 + i
        put(d, f"A{rr}", a[0], "label")
        for j, col in enumerate("BCDEFGHIJ"):
            put(d, f"{col}{rr}", a[1 + j], "in", fm[j])
        put(d, f"K{rr}", a[10], "in", align=CENTER)
        put(d, f"L{rr}", 115 if i < 3 else (15 if i < 6 else None), "in", "0.0")
    dv_list(d, f"K{t0}:K{t0+len(ter)-1}", ["CUMPLE", "NO CUMPLE"])
    NT = len(ter)
    b.row = t0 + NT + 1

    def build(nm, flavor):
        if flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Ensayo de impulso",
                        "Niveles BIL: C57.12.00 Tabla 4. Secuencia: onda reducida, onda cortada 110 % BIL, onda plena. Polaridad negativa.")
            cl = "IEEE C57.12.00 Tabla 4 / C57.12.90 cl. 10"
            nr.param("tv", "Tolerancia de amplitud onda plena (±%)", 3, "0.0", "VERIFICAR.")
            nr.param("red_lo", "Onda reducida — mínimo [% de LI]", 50, "0", "IEEE: 50–70 % (VERIFICAR).")
            nr.param("red_hi", "Onda reducida — máximo [% de LI]", 70, "0")
            nr.param("t1_lo", "T1 mínimo [µs]", 1.0, "0.00", "VERIFICAR.")
            nr.param("t1_hi", "T1 máximo [µs]", 2.5, "0.00", "Frente mayor admisible en devanados de alta inductancia (hasta ~13 µs según IEC/IEEE). VERIFICAR.")
            nr.param("t2_lo", "T2 mínimo [µs]", 40, "0.0", "VERIFICAR.")
            nr.param("os", "Sobreimpulso máximo [%]", 10, "0.0", "VERIFICAR.")
            nr.param("tc_lo", "Tiempo al corte — mínimo [µs]", 3.0, "0.0", "IEEE: ≥ 3 µs (VERIFICAR).")
            nr.param("tc_hi", "Tiempo al corte — máximo [µs]", 6.0, "0.0")
            nr.param("ch", "Factor onda cortada (× LI)", 1.1, "0.00", "IEEE: 110 % del BIL.")
        else:
            nr = b.norm(nm, "IEC 60076-3 / IEC 60060-1 — Ensayo de impulso" if flavor == "IEC" else "Chile — Ensayo de impulso",
                        "Niveles: IEC 60076-3 Tabla 2. Forma de onda: 1,2/50 µs según IEC 60060-1. Onda cortada: 1,1 × LI, corte entre 2 y 6 µs." if flavor == "IEC" else
                        "Criterio por defecto: IEC 60076-3 (NCh 2). Ajuste a la especificación del mandante.")
            cl = "IEC 60076-3 / IEC 60060-1" if flavor == "IEC" else CL_TXT
            nr.param("tv", "Tolerancia de amplitud onda plena (±%)", 3, "0.0", "IEC 60060-1: ±3 %. VERIFICAR.")
            nr.param("red_lo", "Onda reducida — mínimo [% de LI]", 50, "0", "IEC 60076-3: 50–75 % (VERIFICAR).")
            nr.param("red_hi", "Onda reducida — máximo [% de LI]", 75, "0")
            nr.param("t1_lo", "T1 mínimo [µs]", 0.84, "0.00", "1,2 µs −30 %.")
            nr.param("t1_hi", "T1 máximo [µs]", 1.56, "0.00", "1,2 µs +30 %. IEC 60076-3 admite frentes mayores (hasta ~13 µs) en devanados de alta inductancia: ajuste si corresponde.")
            nr.param("t2_lo", "T2 mínimo [µs]", 40, "0.0", "IEC 60076-3: tiempo al valor mitad ≥ 40 µs (VERIFICAR).")
            nr.param("os", "Sobreimpulso máximo [%]", 10, "0.0", "IEC 60060-1:2010 (VERIFICAR).")
            nr.param("tc_lo", "Tiempo al corte — mínimo [µs]", 2.0, "0.0", "IEC 60076-3: 2 a 6 µs (VERIFICAR).")
            nr.param("tc_hi", "Tiempo al corte — máximo [µs]", 6.0, "0.0")
            nr.param("ch", "Factor onda cortada (× LI)", 1.1, "0.00", "IEC 60076-3: LIC = 1,1 × LI.")
        lt = level_table(nr, flavor)
        ver = "VERIFICAR"
        nr.sec("IMPULSO ATMOSFÉRICO POR TERMINAL")
        for i in range(NT):
            rr = t0 + i
            pt = f'=IF(Datos!$E${rr}="","",Datos!$A${rr})'
            cls = f"Datos!$L${rr}" if flavor == "IEEE" else f"Datos!$C${rr}"
            nr.check("Nivel LI especificado es normalizado", pt, _member(flavor, f"Datos!$B${rr}", cls, lt, "li"), "Sí", "eq", None, None, "LI de placa debe figurar en la tabla", cl, ver, "", "@")
            nr.check("Amplitud onda plena vs LI [%]", pt, f"=Datos!$E${rr}", f"=Datos!$B${rr}", "dev", f"=-{nr.p['tv']}", f"={nr.p['tv']}", "|Desv.| ≤ tolerancia", cl, ver, "", "0.0")
            nr.check("Onda reducida [% de LI]", pt, f'=IF(OR(Datos!$D${rr}="",Datos!$B${rr}=""),"",Datos!$D${rr}/Datos!$B${rr}*100)', None, "rng", f"={nr.p['red_lo']}", f"={nr.p['red_hi']}", "Dentro del rango permitido", cl, ver, "", "0.0")
            nr.check("Tiempo de frente T1 [µs]", pt, f'=IF(Datos!$F${rr}="","",Datos!$F${rr})', None, "rng", f"={nr.p['t1_lo']}", f"={nr.p['t1_hi']}", "T1 dentro de tolerancia", cl, ver, "", "0.00")
            nr.check("Tiempo al valor mitad T2 [µs]", pt, f'=IF(Datos!$G${rr}="","",Datos!$G${rr})', None, "rng", f"={nr.p['t2_lo']}", None, "T2 ≥ mínimo", cl, ver, "", "0.0")
            nr.check("Sobreimpulso [%]", pt, f'=IF(Datos!$H${rr}="","",Datos!$H${rr})', None, "rng", None, f"={nr.p['os']}", "Sobreimpulso ≤ máximo", cl, ver, "", "0.0")
            nr.check("Amplitud onda cortada vs (factor × LI) [%]", pt, f"=Datos!$I${rr}", f'=IF(Datos!$B${rr}="","",{nr.p["ch"]}*Datos!$B${rr})', "dev", f"=-{nr.p['tv']}", f"={nr.p['tv']}", "|Desv.| ≤ tolerancia", cl, ver, "", "0.0")
            nr.check("Tiempo al corte Tc [µs]", pt, f'=IF(Datos!$J${rr}="","",Datos!$J${rr})', None, "rng", f"={nr.p['tc_lo']}", f"={nr.p['tc_hi']}", "Tc dentro del rango", cl, ver, "", "0.0")
            nr.check("Comparación de oscilogramas", pt, f'=IF(Datos!$E${rr}="","",Datos!$K${rr})', None, "manual", None, None, "Sin diferencias significativas entre ondas (criterio de aprobación)", cl, "CONTRASTADO",
                     "Resultado = lo seleccionado en Datos (columna K).", "@")
            ws = nr.ws
            c = ws[f"D{nr.row-1}"]; c.font = F_LINK; c.fill = PatternFill(fill_type=None)
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 09  DESCARGAS PARCIALES
# ======================================================================
def t09(path):
    b = Book("09", "ENSAYO 09 — DESCARGAS PARCIALES (TENSIÓN INDUCIDA ACLD)",
             "Calcula los niveles de tensión requeridos (U1, U2, 1,2·Um/√3), verifica que se alcanzaron, evalúa el nivel de carga aparente en cada etapa y el ruido de fondo.",
             ["4) Ingrese por terminal el ruido de fondo y la carga aparente máxima en cada etapa del ensayo (pC).",
              "5) Indique si hubo un aumento sostenido de DP durante la etapa U2 (criterio de rechazo)."])
    b.id_block()
    n = b.key
    d = b.d
    b.sec("2. TENSIONES Y DURACIONES ALCANZADAS")
    b.kv("u1_al", "U1 (preesfuerzo) alcanzada, fase–tierra", "kV", 123.0, "0.0")
    b.kv("t1_al", "Duración de U1", "s", 300, "0")
    b.kv("u2_al", "U2 alcanzada, fase–tierra", "kV", 112.0, "0.0")
    b.kv("t2_al", "Duración de U2", "min", 60, "0")
    b.kv("u3_al", "Nivel de medición previo/posterior (1,2·Um/√3) alcanzado", "kV", 85.5, "0.0")
    b.sec("3. CARGA APARENTE MEDIDA POR TERMINAL")
    r = b.row
    table_header(d, r, ["Terminal", "Ruido de fondo [pC]", "DP a nivel previo 1,2·Um/√3 [pC]", "DP máx. durante U2 [pC]", "DP a nivel posterior 1,2·Um/√3 [pC]", "¿Aumento sostenido de DP en U2?"], 52)
    pdt = [("AT — fase 1", 18, 25, 62, 30, "No"), ("AT — fase 2", 20, 28, 75, 33, "No"), ("AT — fase 3", 17, 24, 58, 27, "No"),
           ("", None, None, None, None, None)]
    p0 = r + 1
    for i, a in enumerate(pdt):
        rr = p0 + i
        put(d, f"A{rr}", a[0] or None, "in")
        for col, v in zip("BCDE", a[1:5]):
            put(d, f"{col}{rr}", v, "in", "0")
        put(d, f"F{rr}", a[5], "in", align=CENTER)
    dv_list(d, f"F{p0}:F{p0+len(pdt)-1}", ["No", "Sí"])
    NP = len(pdt)
    b.row = p0 + NP + 1

    def build(nm, flavor):
        base_v = n["um_at"] if flavor != "IEEE" else n["un_at"]
        if flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Descargas parciales",
                        "Medición de DP durante el ensayo de tensión inducida: preesfuerzo y nivel de mantención referidos a la tensión nominal fase–neutro (pu).")
            cl = "IEEE C57.12.00 / C57.12.90 (medición de DP)"
            nr.param("m1", "Preesfuerzo U1 [× Vn/√3]", 1.5, "0.00", "VERIFICAR.")
            nr.param("m2", "Nivel de mantención U2 [× Vn/√3]", 1.2, "0.00", "VERIFICAR.")
            nr.param("m3", "Nivel de medición pre/post [× Vn/√3]", 1.1, "0.00", "VERIFICAR.")
            nr.param("q2", "Límite DP en U2 [pC]", 500, "0", "IEEE: 500 pC (VERIFICAR edición vigente).")
            nr.param("q3", "Límite DP en niveles previo/posterior [pC]", 500, "0", "VERIFICAR.")
            nr.param("tmin", "Duración mínima de U2 [min]", 60, "0", "VERIFICAR.")
        else:
            nr = b.norm(nm, "IEC 60076-3 / IEC 60270 — Descargas parciales (ACLD)" if flavor == "IEC" else "Chile — Descargas parciales",
                        "ACLD: U1 = 1,7·Um/√3 (preesfuerzo), U2 = 1,58·Um/√3 (mantención con medición de DP). Medición según IEC 60270." if flavor == "IEC" else
                        "Criterio por defecto: IEC 60076-3 (NCh 2). Ajuste a la especificación del mandante.")
            cl = "IEC 60076-3 (ACLD) / IEC 60270" if flavor == "IEC" else CL_TXT
            nr.param("m1", "Preesfuerzo U1 [× Um/√3]", 1.7, "0.00", "IEC 60076-3:2013 (VERIFICAR).")
            nr.param("m2", "Nivel de mantención U2 [× Um/√3]", 1.58, "0.00", "IEC 60076-3:2013 (VERIFICAR; ediciones previas usaban 1,5).")
            nr.param("m3", "Nivel de medición pre/post [× Um/√3]", 1.2, "0.00")
            nr.param("q2", "Límite DP en U2 [pC]", 250, "0", "IEC 60076-3:2013: 250 pC (ediciones previas: 500 pC). VERIFICAR.")
            nr.param("q3", "Límite DP a 1,2·Um/√3 [pC]", 100, "0", "VALOR TENTATIVO — confirmar con la norma.")
            nr.param("tmin", "Duración mínima de U2 [min]", 60, "0", "60 min para Um ≥ 170 kV; 30 min en niveles menores (VERIFICAR).")
        nr.param("bg", "Ruido de fondo máximo [% del límite en U2]", 50, "0", "IEC 60270: ruido de fondo < 50 % del nivel especificado.")
        nr.param("u1_req", "U1 requerida [kV]", f"={nr.p['m1']}*{base_v}/SQRT(3)", "0.0", "", False)
        nr.param("u2_req", "U2 requerida [kV]", f"={nr.p['m2']}*{base_v}/SQRT(3)", "0.0", "", False)
        nr.param("u3_req", "Nivel pre/post requerido [kV]", f"={nr.p['m3']}*{base_v}/SQRT(3)", "0.0", "", False)
        ver = "VERIFICAR"
        nr.sec("VERIFICACIÓN DE TENSIONES Y DURACIÓN")
        nr.check("U1 alcanzada vs requerida [%]", "Preesfuerzo", f"={n['u1_al']}", f"={nr.p['u1_req']}", "dev", -3, 3, "|Desv.| ≤ 3 %", cl, ver, "", "0.0")
        nr.check("U2 alcanzada vs requerida [%]", "Mantención", f"={n['u2_al']}", f"={nr.p['u2_req']}", "dev", -3, 3, "|Desv.| ≤ 3 %", cl, ver, "", "0.0")
        nr.check("Nivel pre/post alcanzado vs requerido [%]", "Medición", f"={n['u3_al']}", f"={nr.p['u3_req']}", "dev", -3, 3, "|Desv.| ≤ 3 %", cl, ver, "", "0.0")
        nr.check("Duración de U2 [min]", "Mantención", f"={n['t2_al']}", f"={nr.p['tmin']}", "rng", f"={nr.p['tmin']}", None, "Duración ≥ mínima", cl, ver, "", "0")
        nr.sec("CARGA APARENTE POR TERMINAL")
        for i in range(NP):
            rr = p0 + i
            pt = f'=IF(Datos!$A${rr}="","",Datos!$A${rr})'
            nr.check("Ruido de fondo [pC]", pt, f'=IF(Datos!$B${rr}="","",Datos!$B${rr})', None, "rng", None, f"={nr.p['bg']}/100*{nr.p['q2']}", "Ruido ≤ 50 % del límite en U2", cl, "CONTRASTADO", "", "0")
            nr.check("DP a nivel previo [pC]", pt, f'=IF(Datos!$C${rr}="","",Datos!$C${rr})', None, "rng", None, f"={nr.p['q3']}", "Q ≤ límite", cl, ver, "", "0")
            nr.check("DP máx. durante U2 [pC]", pt, f'=IF(Datos!$D${rr}="","",Datos!$D${rr})', None, "rng", None, f"={nr.p['q2']}", "Q ≤ límite", cl, ver, "", "0")
            nr.check("DP a nivel posterior [pC]", pt, f'=IF(Datos!$E${rr}="","",Datos!$E${rr})', None, "rng", None, f"={nr.p['q3']}", "Q ≤ límite", cl, ver, "", "0")
            nr.check("Sin aumento sostenido de DP en U2", pt, f'=IF(Datos!$B${rr}="","",Datos!$F${rr})', "No", "eq", None, None, "Sin tendencia creciente ni aumento sostenido", cl, "CONTRASTADO", "", "@")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)
