# -*- coding: utf-8 -*-
from xl_lib import *

CL_TXT = "NCh 2 (serie, equivalente IEC 60076) — numeral por confirmar"

def tap_table_cols(b, ws_row):
    pass

# ======================================================================
# 01  RELACIÓN DE TRANSFORMACIÓN Y GRUPO DE CONEXIÓN
# ======================================================================
def t01(path):
    b = Book("01", "ENSAYO 01 — RELACIÓN DE TRANSFORMACIÓN Y GRUPO DE CONEXIÓN",
             "Evalúa la relación de transformación medida (TTR o método de tensiones) en cada posición del cambiador de tomas contra la relación teórica de placa, "
             "y verifica el grupo de conexión / desfase, según IEC 60076-1, IEEE C57.12.00 / C57.12.90 y criterio chileno equivalente.",
             ["4) En la tabla de tomas ingrese la tensión AT de placa de cada posición y las 3 lecturas de relación del TTR (fases 1-2-3). Máx. 33 posiciones.",
              "5) La relación teórica se calcula como relación de espiras por fase, considerando la conexión (D / Y) de cada devanado."])
    b.id_block()
    b.sec("2. CONFIGURACIÓN DE LA MEDICIÓN")
    b.kv("tap_ppal", "Posición del tap principal", "N°", 9, "0")
    b.kv("grupo_med", "Grupo de conexión medido (TTR / método de tensiones)", "", "YNd11", dv=GROUPS)
    n = b.key
    b.kv("f_at", "Factor tensión fase/línea AT — calculado", "", f'=IF({n["fases"]}=1,1,IF({n["conn_at"]}="D",1,1/SQRT(3)))', "0.0000", calc=True)
    b.kv("f_bt", "Factor tensión fase/línea BT — calculado", "", f'=IF({n["fases"]}=1,1,IF({n["conn_bt"]}="D",1,1/SQRT(3)))', "0.0000", calc=True)
    b.sec("3. MEDICIONES POR POSICIÓN DE TAP")
    d = b.d
    hdr = ["Tap N°", "V AT placa [kV]", "V BT placa [kV]", "Relación teórica (espiras/fase)", "Medido F1", "Medido F2", "Medido F3",
           "Desv. F1 [%]", "Desv. F2 [%]", "Desv. F3 [%]", "Desv. máx |%|"]
    r = b.row
    for i, h in enumerate(hdr):
        c = d.cell(r, i + 1, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER; c.border = BORDER
    d.row_dimensions[r].height = 40
    r0 = r + 1
    NT = 33
    for i in range(NT):
        rr = r0 + i
        k = i + 1
        if k <= 17:
            vat = round(110 * (1 + (9 - k) * 0.0125), 4)
            th = (vat / (3 ** 0.5)) / 13.8
            eps = [0.0002, -0.0003, 0.0004, -0.0001, 0.0003][k % 5]
            m1, m2, m3 = [round(th * (1 + eps + e), 4) for e in (0, 0.0001, -0.0001)]
            put(d, f"A{rr}", k, "in", "0"); put(d, f"B{rr}", vat, "in", "0.000")
            put(d, f"E{rr}", m1, "in", "0.0000"); put(d, f"F{rr}", m2, "in", "0.0000"); put(d, f"G{rr}", m3, "in", "0.0000")
        else:
            for col in "ABEFG":
                put(d, f"{col}{rr}", None, "in", "0.0000")
        put(d, f"C{rr}", f'=IF(B{rr}="","",{n["un_bt"]})', "calc", "0.000")
        put(d, f"D{rr}", f'=IF(OR(B{rr}="",C{rr}=""),"",(B{rr}*{n["f_at"]})/(C{rr}*{n["f_bt"]}))', "calc", "0.0000")
        for src, dst in zip("EFG", "HIJ"):
            put(d, f"{dst}{rr}", f'=IF(OR({src}{rr}="",D{rr}=""),"",({src}{rr}-D{rr})/D{rr}*100)', "calc", "0.000")
        put(d, f"K{rr}", f'=IF(COUNT(H{rr}:J{rr})=0,"",MAX(IF(H{rr}="",0,ABS(H{rr})),IF(I{rr}="",0,ABS(I{rr})),IF(J{rr}="",0,ABS(J{rr}))))', "calc", "0.000")
    b.row = r0 + NT + 1

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076-1:2011 — Relación de transformación y grupo de conexión",
                        "Ensayo: cl. 11.3 (relación y desfase). Tolerancias: cl. 10 (Tolerancias).")
            nr.param("tol", "Tolerancia de relación ±% (tap principal)", f'=MIN(0.5,{n["z_gar"]}/10)', "0.000",
                     "Menor entre ±0,5 % y ±1/10 de la impedancia (%) del tap principal. Otras tomas: a convenir, no menor que este valor.")
            cl, ver = "IEC 60076-1 cl. 10 / 11.3", "VERIFICAR"
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Relación de transformación y polaridad",
                        "Tolerancia ±0,5 % de la relación de placa en todas las posiciones (C57.12.00). Método de ensayo: C57.12.90.")
            nr.param("tol", "Tolerancia de relación ±%", 0.5, "0.000", "IEEE C57.12.00: ±0,5 % de las tensiones de placa en todas las derivaciones.")
            cl, ver = "IEEE C57.12.00 (tolerancias) / C57.12.90 (ensayo)", "CONTRASTADO"
        else:
            nr = b.norm(nm, "Chile — Relación de transformación y grupo de conexión",
                        "Se aplica por defecto la tolerancia IEC 60076-1 (NCh 2 adopta la serie IEC 76/60076). Confirme numeral NCh y la especificación del mandante.")
            nr.param("tol", "Tolerancia de relación ±%", f'=MIN(0.5,{n["z_gar"]}/10)', "0.000", "Editable: use el valor de la especificación del mandante si es más exigente.")
            cl, ver = CL_TXT, "VERIFICAR"
        nr.sec("RELACIÓN DE TRANSFORMACIÓN — desviación máxima entre las 3 fases respecto de la relación teórica")
        for i in range(NT):
            rr = r0 + i
            nr.check("Desviación máx. de relación |%|", f'=IF(Datos!$A${rr}="","",Datos!$A${rr})',
                     f"=Datos!$K${rr}", None, "rng", None, f"={nr.p['tol']}",
                     f"|Desviación| ≤ tolerancia (±{'0,5 %' if flavor=='IEEE' else 'mín(0,5 %; Z/10)'})", cl, ver, "", "0.000")
        nr.sec("GRUPO DE CONEXIÓN / DESFASE")
        nr.check("Grupo de conexión medido = placa", "Todas", f'={n["grupo_med"]}', f'={n["grupo"]}', "eq", None, None,
                 "El grupo medido debe coincidir con el de placa", cl, "CONTRASTADO" if flavor != "CL" else ver, "", "@")
        return nr
    build("IEC 60076", "IEC")
    build("IEEE C57", "IEEE")
    build("Chile NCh-SEC", "CL")
    finalize(b, path)


# helper genérico: tabla en hoja Datos
def table_header(d, r, hdr, h=40):
    for i, h_ in enumerate(hdr):
        c = d.cell(r, i + 1, h_); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER; c.border = BORDER
    d.row_dimensions[r].height = h

# ======================================================================
# 02  RESISTENCIA DE DEVANADOS
# ======================================================================
def t02(path):
    b = Book("02", "ENSAYO 02 — RESISTENCIA ÓHMICA DE DEVANADOS",
             "Mide la resistencia de cada devanado y posición de tap, la corrige a la temperatura de referencia de cada norma, evalúa el desequilibrio entre fases "
             "y la desviación contra el valor de fábrica.",
             ["4) Ingrese las 3 lecturas de resistencia (entre terminales de línea, o fase-neutro si el neutro es accesible) y la temperatura media del devanado. Use una sola unidad (mΩ).",
              "5) Valor de fábrica: opcional. Si lo ingresa, la plantilla lo compara a la misma temperatura."])
    b.id_block()
    n = b.key
    b.sec("2. PARÁMETROS DE LA MEDICIÓN")
    b.kv("th_ref_iec", "Temperatura de referencia — IEC 60076", "°C", 75, "0", note="IEC 60076-1: 75 °C para transformadores en aceite (confirmar según clase térmica)")
    b.kv("th_ref_ieee", "Temperatura de referencia — IEEE", "°C", 85, "0", note="IEEE C57.12.00: 20 °C + elevación media nominal (65 °C → 85 °C; 55 °C → 75 °C)")
    b.kv("th_fab", "Temperatura a la que están referidos los valores de fábrica", "°C", 75, "0")
    b.kv("th_at", "Temperatura media del devanado AT durante la medición", "°C", 42.0, "0.0")
    b.kv("th_bt", "Temperatura media del devanado BT durante la medición", "°C", 42.0, "0.0")
    b.kv("th_ter", "Temperatura media del devanado terciario (si existe)", "°C", None, "0.0")
    d = b.d
    hdr = ["Posición / devanado", "R lectura 1 [mΩ]", "R lectura 2 [mΩ]", "R lectura 3 [mΩ]", "R promedio [mΩ]", "Desequilibrio máx-mín [%]",
           "R prom. @ θref IEC [mΩ]", "R prom. @ θref IEEE [mΩ]", "R fábrica (@θ fábrica) [mΩ]", "R medida @ θ fábrica [mΩ]", "Desv. vs fábrica [%]", "|Desv.| [%]"]
    blocks = {}

    def table(title, key, nrows, thkey, example):
        b.sec(title)
        r = b.row
        table_header(d, r, hdr)
        r0 = r + 1
        for i in range(nrows):
            rr = r0 + i
            ex = example(i) if example else None
            if key == "at":
                put(d, f"A{rr}", (i + 1) if i < 17 else None, "in", "0")
            else:
                put(d, f"A{rr}", "Devanado " + key.upper(), "label")
            for j, col in enumerate("BCD"):
                put(d, f"{col}{rr}", ex[j] if ex else None, "in", "0.000")
            put(d, f"I{rr}", ex[3] if ex else None, "in", "0.000")
            put(d, f"E{rr}", f'=IF(COUNT(B{rr}:D{rr})=0,"",AVERAGE(B{rr}:D{rr}))', "calc", "0.000")
            put(d, f"F{rr}", f'=IF(COUNT(B{rr}:D{rr})<3,"",(MAX(B{rr}:D{rr})-MIN(B{rr}:D{rr}))/E{rr}*100)', "calc", "0.00")
            T = n["t_mat"]; th = n[thkey]
            put(d, f"G{rr}", f'=IF(E{rr}="","",E{rr}*({T}+{n["th_ref_iec"]})/({T}+{th}))', "calc", "0.000")
            put(d, f"H{rr}", f'=IF(E{rr}="","",E{rr}*({T}+{n["th_ref_ieee"]})/({T}+{th}))', "calc", "0.000")
            put(d, f"J{rr}", f'=IF(E{rr}="","",E{rr}*({T}+{n["th_fab"]})/({T}+{th}))', "calc", "0.000")
            put(d, f"K{rr}", f'=IF(OR(J{rr}="",I{rr}=""),"",(J{rr}-I{rr})/I{rr}*100)', "calc", "0.00")
            put(d, f"L{rr}", f'=IF(K{rr}="","",ABS(K{rr}))', "calc", "0.00")
        b.row = r0 + nrows + 1
        blocks[key] = (r0, nrows)

    def ex_at(i):
        if i >= 17: return None
        base = 820 - i * 22.0      # mΩ aprox. por posición
        fab = base * (310 / (235 + 42)) * 1.0
        return (round(base * 1.000, 3), round(base * 1.004, 3), round(base * 0.997, 3), round(fab * 1.003, 3))
    table("3. DEVANADO AT — POR POSICIÓN DE TAP", "at", 33, "th_at", ex_at)
    table("4. DEVANADO BT", "bt", 1, "th_bt", lambda i: (8.10, 8.12, 8.09, round(8.11 * 310 / 277, 3)))
    table("5. DEVANADO TERCIARIO (si existe)", "ter", 1, "th_ter", None)

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076-1:2011 — Resistencia de devanados",
                        "Ensayo: cl. 11.2. La norma no fija un límite de aceptación: el valor se usa para corregir pérdidas y se compara con el diseño/fábrica.")
            thc, cl = "G", "IEC 60076-1 cl. 11.2"
            nr.param("thref", "Temperatura de referencia", f'={n["th_ref_iec"]}', "0")
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.90 / C57.152 — Resistencia de devanados",
                        "Ensayo: C57.12.90 cl. 5 (medición y corrección a temperatura de referencia). Interpretación en campo: C57.152.")
            thc, cl = "H", "IEEE C57.12.90 cl. 5 / C57.152"
            nr.param("thref", "Temperatura de referencia", f'={n["th_ref_ieee"]}', "0")
        else:
            nr = b.norm(nm, "Chile — Resistencia de devanados",
                        "Criterio por defecto equivalente a IEC 60076-1 (NCh 2). Ajuste los límites a la especificación del mandante.")
            thc, cl = "G", CL_TXT
            nr.param("thref", "Temperatura de referencia", f'={n["th_ref_iec"]}', "0")
        nr.param("u_ok", "Desequilibrio entre fases — límite 'bueno' [%]", 2, "0.0", "Práctica de campo (no normativo).")
        nr.param("u_max", "Desequilibrio entre fases — límite 'regular' [%]", 5, "0.0", "Guía MINEM (Perú, 2008): variación admisible 5 %.")
        nr.param("f_ok", "Desviación vs fábrica — límite 'bueno' [%]", 2, "0.0", "Práctica de campo.")
        nr.param("f_max", "Desviación vs fábrica — límite 'regular' [%]", 5, "0.0", "Práctica de campo / guía MINEM.")
        ver = "VERIFICAR"
        for key, nm_ in (("at", "Devanado AT"), ("bt", "Devanado BT"), ("ter", "Devanado terciario")):
            r0, nr_ = blocks[key]
            nr.sec(nm_.upper())
            for i in range(nr_):
                rr = r0 + i
                pt = f'=IF(Datos!$A${rr}="","",Datos!$A${rr})' if key == "at" else nm_
                if key == "at":
                    pt = f'=IF(Datos!$E${rr}="","","Tap "&Datos!$A${rr})'
                nr.check("R promedio corregida a θref [mΩ]", pt, f"=Datos!${thc}${rr}", None, "info", None, None,
                         "Valor informativo (se usa en cálculo de pérdidas)", cl, ver, "", "0.000")
                nr.check("Desequilibrio entre fases [%]", pt, f"=Datos!$F${rr}", None, "gradeL", f"={nr.p['u_ok']}", f"={nr.p['u_max']}",
                         "≤ 'bueno': CUMPLE; ≤ 'regular': OBSERVAR; mayor: NO CUMPLE", cl + " / práctica", ver, "", "0.00")
                nr.check("Desviación vs valor de fábrica [%]", pt, f"=Datos!$L${rr}", None, "gradeL", f"={nr.p['f_ok']}", f"={nr.p['f_max']}",
                         "|Desv.| ≤ 'bueno': CUMPLE; ≤ 'regular': OBSERVAR; mayor: NO CUMPLE", cl + " / práctica", ver, "Se evalúa solo si ingresó el valor de fábrica.", "0.00")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)

# ======================================================================
# 03  PÉRDIDAS Y CORRIENTE EN VACÍO
# ======================================================================
def t03(path):
    b = Book("03", "ENSAYO 03 — PÉRDIDAS Y CORRIENTE DE EXCITACIÓN EN VACÍO",
             "Corrige las pérdidas en vacío por forma de onda (IEC 60076-1 cl. 11.5), calcula la corriente de vacío en % y compara con los valores garantizados "
             "aplicando las tolerancias de IEC, IEEE y Chile.",
             ["4) Ingrese las lecturas ya multiplicadas por las razones de transformación de los TT/TC y el factor del vatímetro.",
              "5) La fila de 100 % de la tensión nominal es la que se evalúa contra lo garantizado; 90 % y 110 % se muestran como información de curva de saturación."])
    b.id_block()
    n = b.key
    b.sec("2. CONDICIONES DEL ENSAYO")
    b.kv("dev_exc", "Devanado excitado", "", "BT", dv=["AT", "BT"])
    b.kv("un_exc", "Tensión nominal del devanado excitado (entre líneas)", "kV", f'=IF({n["dev_exc"]}="AT",{n["un_at"]},{n["un_bt"]})', "0.000", calc=True)
    b.kv("in_exc", "Corriente nominal del devanado excitado", "A", f'=IF({n["dev_exc"]}="AT",{n["in_at"]},{n["in_bt"]})', "0.00", calc=True)
    b.kv("d_max", "Diferencia máx. admisible entre voltímetros rms y de valor medio", "%", 3.0, "0.0", note="IEC 60076-1 cl. 11.5: si la diferencia excede ~3 % el ensayo no es válido (confirmar)")
    b.sec("3. MEDICIONES")
    d = b.d
    r = b.row
    table_header(d, r, ["% de tensión nominal", "U rms [kV]", "U valor medio escalado [kV]", "d = (U'−U)/U' [%]", "P medida Pm [kW]",
                        "P0 corregida = Pm(1+d) [kW]", "I fase 1 [A]", "I fase 2 [A]", "I fase 3 [A]", "I0 promedio [A]", "I0 [% de In]", "Validez forma de onda"], 52)
    ex = {90: (12.42, 12.40, 15.1, 2.6, 2.9, 2.7), 100: (13.80, 13.77, 21.6, 3.6, 4.0, 3.7), 110: (15.18, 15.12, 31.0, 11.0, 12.4, 11.3)}
    rows = {}
    for i, pct in enumerate((90, 100, 110)):
        rr = r + 1 + i
        rows[pct] = rr
        e = ex[pct]
        put(d, f"A{rr}", pct, "label", "0\"%\"")
        put(d, f"B{rr}", e[0], "in", "0.000"); put(d, f"C{rr}", e[1], "in", "0.000")
        put(d, f"D{rr}", f'=IF(OR(B{rr}="",C{rr}=""),"",(B{rr}-C{rr})/B{rr}*100)', "calc", "0.00")
        put(d, f"E{rr}", e[2], "in", "0.00")
        put(d, f"F{rr}", f'=IF(OR(E{rr}="",D{rr}=""),"",E{rr}*(1+D{rr}/100))', "calc", "0.00")
        for col, v in zip("GHI", e[3:]):
            put(d, f"{col}{rr}", v, "in", "0.000")
        put(d, f"J{rr}", f'=IF(COUNT(G{rr}:I{rr})=0,"",AVERAGE(G{rr}:I{rr}))', "calc", "0.000")
        put(d, f"K{rr}", f'=IF(J{rr}="","",J{rr}/{n["in_exc"]}*100)', "calc", "0.000")
        put(d, f"L{rr}", f'=IF(D{rr}="","",IF(ABS(D{rr})<={n["d_max"]},"OK","REVISAR"))', "calc", align=CENTER)
    b.row = r + 5
    rr = rows[100]

    def build(nm, flavor):
        if flavor == "IEC":
            nr = b.norm(nm, "IEC 60076-1:2011 — Pérdidas y corriente en vacío",
                        "Ensayo: cl. 11.5. Tolerancias: cl. 10 (pérdidas totales +10 %, cada componente +15 %, corriente de vacío +30 %).")
            nr.param("tp0", "Tolerancia pérdidas en vacío (+%)", 15, "0.0", "Cada componente de pérdidas +15 % siempre que el total no exceda +10 %.")
            nr.param("ti0", "Tolerancia corriente de vacío (+%)", 30, "0.0", "IEC 60076-1 cl. 10: +30 % del valor declarado.")
            cl, ver = "IEC 60076-1 cl. 10 / 11.5", "CONTRASTADO"
        elif flavor == "IEEE":
            nr = b.norm(nm, "IEEE C57.12.00 / C57.12.90 — Pérdidas y corriente en vacío",
                        "Tolerancias: C57.12.00 Tabla 19 (pérdidas en vacío +10 %, pérdidas totales +6 %). Ensayo: C57.12.90.")
            nr.param("tp0", "Tolerancia pérdidas en vacío (+%)", 10, "0.0", "IEEE C57.12.00 Tabla 19.")
            nr.param("ti0", "Tolerancia corriente de vacío (+%) — opcional", None, "0.0", "C57.12.00 no fija tolerancia numérica: déjela vacía para solo informar, o ingrese la de la especificación.")
            cl, ver = "IEEE C57.12.00 Tabla 19 / C57.12.90", "CONTRASTADO"
        else:
            nr = b.norm(nm, "Chile — Pérdidas y corriente en vacío",
                        "Criterio por defecto: IEC 60076-1 (NCh 2). Para transformadores de distribución verifique además el protocolo SEC de eficiencia energética vigente.")
            nr.param("tp0", "Tolerancia pérdidas en vacío (+%)", 15, "0.0", "Editable. Use 0 si la especificación del mandante no admite tolerancia positiva.")
            nr.param("ti0", "Tolerancia corriente de vacío (+%)", 30, "0.0")
            cl, ver = CL_TXT, "VERIFICAR"
        nr.sec("PÉRDIDAS Y CORRIENTE A TENSIÓN NOMINAL (100 %)")
        nr.check("Validez del ensayo: diferencia de forma de onda |d| [%]", "100 % Un", f'=IF(Datos!$D${rr}="","",ABS(Datos!$D${rr}))', None, "rng", None, f'={n["d_max"]}',
                 "|d| ≤ límite de validez", "IEC 60076-1 cl. 11.5 / IEEE C57.12.90", "VERIFICAR", "Si no cumple, el ensayo no es válido: repetir con tensión sinusoidal.", "0.00")
        nr.check("Pérdidas en vacío corregidas P0 [kW]", "100 % Un", f"=Datos!$F${rr}", f'={n["p0_gar"]}', "dev", None, f"={nr.p['tp0']}",
                 "Desviación respecto de lo garantizado ≤ +tolerancia", cl, ver, "", "0.00")
        nr.check("Corriente de vacío I0 [%]", "100 % Un", f"=Datos!$K${rr}", f'={n["i0_gar"]}', "dev" if flavor != "IEEE" else "dev", None, f'=IF({nr.p["ti0"]}="","",{nr.p["ti0"]})',
                 "Desviación respecto de lo garantizado ≤ +tolerancia (sin límite si la tolerancia está vacía)", cl, ver if flavor != "IEEE" else "VERIFICAR", "", "0.000")
        nr.sec("CURVA DE SATURACIÓN (informativo)")
        for pct in (90, 110):
            r_ = rows[pct]
            nr.check("Pérdidas P0 corregidas [kW]", f"{pct} % Un", f"=Datos!$F${r_}", None, "info", None, None, "Informativo", cl, ver, "", "0.00")
            nr.check("Corriente de vacío I0 [%]", f"{pct} % Un", f"=Datos!$K${r_}", None, "info", None, None, "Informativo", cl, ver, "", "0.000")
        return nr
    build("IEC 60076", "IEC"); build("IEEE C57", "IEEE"); build("Chile NCh-SEC", "CL")
    finalize(b, path)
