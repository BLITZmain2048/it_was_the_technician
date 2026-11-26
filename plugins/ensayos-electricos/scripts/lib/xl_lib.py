# -*- coding: utf-8 -*-
"""Librería común para generar plantillas Excel de ensayos con evaluación normativa."""
import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.worksheet.properties import PageSetupProperties

FN = "Arial"
F_BASE = Font(name=FN, size=10)
F_BOLD = Font(name=FN, size=10, bold=True)
F_TITLE = Font(name=FN, size=14, bold=True, color="FFFFFF")
F_HDR = Font(name=FN, size=10, bold=True, color="FFFFFF")
F_IN = Font(name=FN, size=10, color="0000FF")          # entradas / criterios editables
F_LINK = Font(name=FN, size=10, color="006100")        # vínculos a otra hoja
F_NOTE = Font(name=FN, size=9, italic=True, color="595959")
F_WARN = Font(name=FN, size=10, bold=True, color="C55A11")

FILL_TITLE = PatternFill("solid", fgColor="1F3864")
FILL_HDR = PatternFill("solid", fgColor="2F5597")
FILL_SEC = PatternFill("solid", fgColor="D9E2F3")
FILL_IN = PatternFill("solid", fgColor="FFF2CC")       # amarillo: celda a completar
FILL_CRIT = PatternFill("solid", fgColor="DDEBF7")     # celeste: criterio editable
FILL_CALC = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="center")
VCENTER = Alignment(vertical="center")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

GROUPS = ["Dd0", "Dd6", "Dyn1", "Dyn5", "Dyn7", "Dyn11", "Dy1", "Dy5", "Dy7", "Dy11",
          "YNd1", "YNd5", "YNd7", "YNd11", "Yd1", "Yd5", "Yd7", "Yd11", "Yyn0", "YNyn0",
          "Yy0", "Yy6", "YNyn6", "Yzn1", "Yzn11", "Dzn0", "Dzn6", "Ii0", "Ii6"]


def style_range(ws, rng, font=None, fill=None, border=None, align=None, fmt=None):
    for row in ws[rng]:
        for c in row:
            if font: c.font = font
            if fill: c.fill = fill
            if border: c.border = border
            if align: c.alignment = align
            if fmt: c.number_format = fmt


def put(ws, addr, value, kind="calc", fmt=None, bold=False, align=None):
    """kind: calc (negro) | in (entrada, azul/amarillo) | crit (criterio editable) | link (verde) | label | note"""
    c = ws[addr]
    c.value = value
    if kind == "in":
        c.font = F_IN; c.fill = FILL_IN; c.border = BORDER
    elif kind == "crit":
        c.font = F_IN; c.fill = FILL_CRIT; c.border = BORDER
    elif kind == "link":
        c.font = F_LINK; c.border = BORDER
    elif kind == "note":
        c.font = F_NOTE
    elif kind == "label":
        c.font = F_BOLD if bold else F_BASE
    else:
        c.font = F_BOLD if bold else F_BASE
        c.border = BORDER
    if fmt: c.number_format = fmt
    c.alignment = align if align else VCENTER
    return c


def dv_list(ws, addr_range, items):
    dv = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True)
    dv.error = "Seleccione un valor de la lista"
    ws.add_data_validation(dv)
    dv.add(addr_range)


def title_bar(ws, text, sub=None, width=12):
    ws["A1"].value = text
    for col in range(1, width + 1):
        ws.cell(1, col).fill = FILL_TITLE
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 26
    if sub:
        ws["A2"].value = sub
        ws["A2"].font = F_NOTE


def section(ws, row, text, width=12):
    for col in range(1, width + 1):
        ws.cell(row, col).fill = FILL_SEC
    ws.cell(row, 1).value = text
    ws.cell(row, 1).font = F_BOLD


class Book:
    def __init__(self, code, title, purpose, steps=None):
        self.code, self.title = code, title
        self.wb = Workbook()
        self.inst = self.wb.active
        self.inst.title = "Instrucciones"
        self.d = self.wb.create_sheet("Datos")
        self.key = {}
        self.norms = []
        self.purpose, self.steps = purpose, steps or []
        self.norm_names = ["IEC 60076", "IEEE C57", "Chile NCh-SEC"]
        d = self.d
        d.sheet_view.showGridLines = False
        for col, w in zip("ABCDEFGHIJKLMN", [66, 12, 22, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16]):
            d.column_dimensions[col].width = w
        title_bar(d, f"DATOS DEL ENSAYO — {title}",
                  "Complete solo las celdas amarillas con texto azul. El resto se calcula.", 12)
        self.row = 4

    # ---------- Datos ----------
    def ref(self, key, absolute=True):
        return self.key[key]

    def kv(self, key, label, unit, value, fmt=None, dv=None, calc=False, note=None):
        r = self.row
        d = self.d
        put(d, f"A{r}", label, "label")
        put(d, f"B{r}", unit, "label")
        put(d, f"C{r}", value, "calc" if calc else "in", fmt)
        if dv:
            dv_list(d, f"C{r}", dv)
        if note:
            put(d, f"D{r}", note, "note")
        self.key[key] = f"Datos!$C${r}"
        self.row += 1
        return r

    def sec(self, text):
        self.row += 1
        section(self.d, self.row, text, 12)
        self.row += 1

    def id_block(self, extra=None):
        self.sec("1. IDENTIFICACIÓN Y DATOS DE PLACA DEL TRANSFORMADOR")
        self.kv("cliente", "Cliente / proyecto", "", "Cliente Ejemplo SpA")
        self.kv("ubic", "Subestación / ubicación", "", "S/E Ejemplo")
        self.kv("fab", "Fabricante", "", "Fabricante Ejemplo")
        self.kv("serie", "N° de serie", "", "TR-0001")
        self.kv("fecha", "Fecha del ensayo", "dd-mm-aaaa", datetime.date(2026, 10, 11), "dd-mm-yyyy")
        self.kv("norma_aplic", "NORMATIVA CONTRACTUAL APLICABLE (define el veredicto global)", "", self.norm_names[0], dv=self.norm_names)
        self.kv("ensayista", "Ensayista / laboratorio", "", "Ing. Ejemplo")
        self.kv("instr", "Instrumento (modelo, N° serie, calibración vigente)", "", "Equipo X / SN123 / cal. 2027-03")
        self.kv("sn", "Potencia nominal Sn (mayor régimen)", "kVA", 30000, "#,##0")
        self.kv("fases", "N° de fases", "1 ó 3", 3, dv=["1", "3"])
        self.kv("frec", "Frecuencia nominal", "Hz", 50, dv=["50", "60"])
        self.kv("un_at", "Tensión nominal AT (entre líneas, tap principal)", "kV", 110, "0.000")
        self.kv("un_bt", "Tensión nominal BT (entre líneas)", "kV", 13.8, "0.000")
        self.kv("conn_at", "Conexión devanado AT", "D / Y", "Y", dv=["D", "Y"])
        self.kv("conn_bt", "Conexión devanado BT", "D / Y", "D", dv=["D", "Y"])
        self.kv("grupo", "Grupo de conexión declarado (placa)", "", "YNd11", dv=GROUPS)
        self.kv("um_at", "Tensión más elevada del equipo Um — AT", "kV", 123, "0.0")
        self.kv("um_bt", "Tensión más elevada del equipo Um — BT", "kV", 17.5, "0.0")
        self.kv("refrig", "Refrigeración", "", "ONAN", dv=["ONAN", "ONAF", "OFAF", "ODAF", "AN", "AF"])
        self.kv("mat", "Material de devanados", "Cu / Al", "Cu", dv=["Cu", "Al"])
        self.kv("z_gar", "Impedancia de cortocircuito garantizada (tap principal)", "%", 10.5, "0.00")
        self.kv("p0_gar", "Pérdidas en vacío garantizadas", "kW", 22.0, "0.00")
        self.kv("pk_gar", "Pérdidas en carga garantizadas (a temp. de referencia)", "kW", 125.0, "0.00")
        self.kv("i0_gar", "Corriente de vacío garantizada", "%", 0.30, "0.000")
        n3 = "IF(" + self.key["fases"] + "=3,SQRT(3),1)"
        self.kv("in_at", "Corriente nominal AT (línea) — calculada", "A",
                f"={self.key['sn']}/({n3}*{self.key['un_at']})", "0.00", calc=True)
        self.kv("in_bt", "Corriente nominal BT (línea) — calculada", "A",
                f"={self.key['sn']}/({n3}*{self.key['un_bt']})", "0.00", calc=True)
        self.kv("t_mat", "Constante térmica del material (235 Cu / 225 Al) — calculada", "°C",
                f'=IF({self.key["mat"]}="Cu",235,225)', "0", calc=True)
        put(self.d, f"A{self.row}", "Los valores precargados son un EJEMPLO (transformador 30 MVA 110/13,8 kV). Reemplácelos por los de su equipo.", "note")
        self.row += 1

    # ---------- Hoja normativa ----------
    def norm(self, name, title, sub, short=None):
        n = Norm(self, name, title, sub)
        self.norms.append(n)
        return n

    # ---------- cierre ----------
    def finish(self, path):
        self._resumen()
        self._instrucciones()
        for ws in self.wb.worksheets:
            ws.sheet_properties.tabColor = {"Instrucciones": "7F7F7F", "Datos": "FFC000", "Resumen": "00B050"}.get(ws.title, "2F5597")
            ws.page_setup.orientation = "landscape"
            ws.page_setup.fitToWidth = 1
            ws.page_setup.fitToHeight = 0
            ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        self.wb.save(path)

    def _resumen(self):
        ws = self.wb.create_sheet("Resumen")
        ws.sheet_view.showGridLines = False
        for col, w in zip("ABCDEFGH", [60, 14, 14, 14, 14, 18, 30, 16]):
            ws.column_dimensions[col].width = w
        title_bar(ws, f"RESUMEN Y VEREDICTO — {self.title}", None, 8)
        r = 3
        put(ws, f"A{r}", "Equipo", "label", bold=True); put(ws, f"B{r}", f'={self.key["serie"]}', "link"); r += 1
        put(ws, f"A{r}", "Cliente / ubicación", "label", bold=True)
        put(ws, f"B{r}", f'={self.key["cliente"]}&" — "&{self.key["ubic"]}', "link"); r += 1
        put(ws, f"A{r}", "Fecha del ensayo", "label", bold=True)
        put(ws, f"B{r}", f'={self.key["fecha"]}', "link", "dd-mm-yyyy"); r += 2
        hdr = ["Normativa / hoja", "CUMPLE", "NO CUMPLE", "OBSERVAR", "Sin dato", "Criterios a VERIFICAR", "VEREDICTO", ""]
        for i, h in enumerate(hdr[:7]):
            c = ws.cell(r, i + 1, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER; c.border = BORDER
        r0 = r + 1
        for n in self.norms:
            r += 1
            q = f"'{n.ws.title}'"
            rng = f"{q}!$I${n.first}:$I${n.last}"
            put(ws, f"A{r}", n.ws.title, "label", bold=True)
            put(ws, f"B{r}", f'=COUNTIF({rng},"CUMPLE")', "calc", "0", align=CENTER)
            put(ws, f"C{r}", f'=COUNTIF({rng},"NO CUMPLE")', "calc", "0", align=CENTER)
            put(ws, f"D{r}", f'=COUNTIF({rng},"OBSERVAR")', "calc", "0", align=CENTER)
            put(ws, f"E{r}", f'=COUNTIF({rng},"—")', "calc", "0", align=CENTER)
            put(ws, f"F{r}", f'=COUNTIF({q}!$L${n.first}:$L${n.last},"VERIFICAR")', "calc", "0", align=CENTER)
            put(ws, f"G{r}", f'=IF(C{r}>0,"NO CUMPLE",IF(B{r}+D{r}=0,IF(COUNTIF({rng},"INFORMATIVO")>0,"SOLO INFORMATIVO","SIN DATOS"),IF(D{r}>0,"CUMPLE CON OBSERVACIONES","CUMPLE")))',
                "calc", bold=True, align=CENTER)
        r1 = r
        r += 2
        put(ws, f"A{r}", "VEREDICTO GLOBAL (según la normativa contractual aplicable)", "label", bold=True)
        ws.merge_cells(f"B{r}:C{r}")
        put(ws, f"B{r}", f'=IFERROR(INDEX(G{r0}:G{r1},MATCH({self.key["norma_aplic"]},A{r0}:A{r1},0)),"Seleccione la normativa en Datos")',
            "calc", bold=True, align=CENTER)
        ws[f"B{r}"].font = Font(name=FN, size=12, bold=True)
        put(ws, f"D{r}", f'="Normativa aplicable: "&{self.key["norma_aplic"]}', "note")
        gl = f"B{r}"
        r += 2
        notes = [
            "• 'Sin dato' = fila sin medición ingresada (no se evalúa). El veredicto considera solo los datos ingresados.",
            "• 'Criterios a VERIFICAR' = límites cargados de memoria técnica que debe confirmar contra su copia oficial de la norma antes de emitir el informe.",
            "• Cada normativa se evalúa de forma independiente. Un equipo diseñado y especificado según IEC no tiene por qué cumplir IEEE (niveles, tolerancias y temperaturas de referencia difieren): el veredicto global usa solo la normativa elegida en Datos.",
            "• La plantilla es una ayuda de cálculo; el informe firmado es responsabilidad del ingeniero que emite el ensayo.",
        ]
        for t in notes:
            put(ws, f"A{r}", t, "note"); r += 1
        for rngc in (f"G{r0}:G{r1}", gl):
            self._cf_verdict(ws, rngc)

    @staticmethod
    def _cf_verdict(ws, rng):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'ISNUMBER(SEARCH("NO CUMPLE",{rng.split(":")[0]}))'],
                                      fill=PatternFill("solid", bgColor="FFC7CE"), font=Font(name=FN, bold=True, color="9C0006"), stopIfTrue=True))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'ISNUMBER(SEARCH("OBSERV",{rng.split(":")[0]}))'],
                                      fill=PatternFill("solid", bgColor="FFEB9C"), font=Font(name=FN, bold=True, color="9C5700"), stopIfTrue=True))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{rng.split(":")[0]}="CUMPLE"'],
                                      fill=PatternFill("solid", bgColor="C6EFCE"), font=Font(name=FN, bold=True, color="006100"), stopIfTrue=True))

    def _instrucciones(self):
        ws = self.inst
        ws.sheet_view.showGridLines = False
        ws.column_dimensions["A"].width = 4
        ws.column_dimensions["B"].width = 34
        ws.column_dimensions["C"].width = 100
        title_bar(ws, f"{self.title}", "Plantilla de ensayo con evaluación normativa automática", 3)
        r = 4
        def line(a, b, bold=False):
            nonlocal r
            put(ws, f"B{r}", a, "label", bold=True)
            c = put(ws, f"C{r}", b, "label"); c.alignment = WRAP
            ws[f"B{r}"].alignment = WRAP
            r += 1
        line("Propósito", self.purpose)
        r += 1
        section(ws, r, "CÓMO USAR", 3); r += 1
        steps = [
            "1) Hoja 'Datos': reemplace los valores de ejemplo en las celdas amarillas (texto azul): placa del equipo y mediciones.",
            "2) Hojas de normativa (IEC / IEEE / Chile): se llenan solas. Cada fila compara su medición con el criterio y entrega CUMPLE / NO CUMPLE / OBSERVAR.",
            "3) Hoja 'Resumen': veredicto por normativa y veredicto global.",
        ] + self.steps
        for s in steps:
            c = put(ws, f"B{r}", s, "label"); ws.merge_cells(f"B{r}:C{r}"); c.alignment = WRAP
            ws.row_dimensions[r].height = 28 if len(s) > 110 else 15
            r += 1
        r += 1
        section(ws, r, "CÓDIGO DE COLORES", 3); r += 1
        put(ws, f"B{r}", "Celda amarilla, texto azul", "in"); put(ws, f"C{r}", "Dato que usted ingresa (medición o dato de placa).", "label"); r += 1
        put(ws, f"B{r}", "Celda celeste, texto azul", "crit"); put(ws, f"C{r}", "Criterio/límite de la norma, editable (por ejemplo para aplicar la especificación del mandante).", "label"); r += 1
        put(ws, f"B{r}", "Celda blanca, texto negro", "calc"); put(ws, f"C{r}", "Fórmula: no modificar.", "label"); r += 1
        put(ws, f"B{r}", "Texto verde", "link"); put(ws, f"C{r}", "Vínculo a otra hoja.", "label"); r += 2
        section(ws, r, "ESTADO DE VERIFICACIÓN DE LOS CRITERIOS (columna 'Verificación' en cada hoja normativa)", 3); r += 1
        line("CONTRASTADO", "Valor coincidente con al menos una fuente pública secundaria consultada (guías técnicas, publicaciones). Aun así, confirme con la edición vigente de la norma.")
        line("VERIFICAR", "Valor cargado desde conocimiento técnico general, sin poder contrastarlo con el texto oficial (las normas IEC/IEEE son de pago). Debe confirmarse contra su copia oficial antes de emitir un informe.")
        r += 1
        section(ws, r, "ADVERTENCIAS", 3); r += 1
        for t in [
            "Las normas IEC e IEEE están protegidas por derechos de autor; esta plantilla cita el numeral/tabla pero no reproduce el texto normativo.",
            "La hoja 'Chile' aplica por defecto los criterios equivalentes de la serie IEC (NCh 2 adopta IEC 60076) y los reglamentos nacionales que se pudieron identificar; el numeral NCh exacto debe confirmarse.",
            "Si el contrato o especificación del mandante fija límites distintos a la norma, edítelos en las celdas celestes de la hoja que corresponda.",
        ]:
            c = put(ws, f"B{r}", t, "label"); ws.merge_cells(f"B{r}:C{r}"); c.alignment = WRAP; ws.row_dimensions[r].height = 28; r += 1


class Norm:
    HEAD = ["N°", "Parámetro", "Punto / fase", "Valor medido", "Valor de referencia", "Desviación",
            "Límite inferior / 'bueno'", "Límite superior / 'regular'", "RESULTADO", "Criterio aplicado", "Cláusula / tabla", "Verificación", "Notas"]

    def __init__(self, book, name, title, sub):
        self.b = book
        self.ws = book.wb.create_sheet(name)
        ws = self.ws
        ws.sheet_view.showGridLines = False
        for col, w in zip("ABCDEFGHIJKLM", [5, 38, 18, 14, 14, 13, 14, 14, 16, 46, 28, 17, 44]):
            ws.column_dimensions[col].width = w
        title_bar(ws, title, sub, 13)
        self.row = 4
        self.p = {}
        self.n = 0
        self.first = None
        self.last = None
        self._hdr_done = False

    # parámetros de criterio (bloque superior)
    def param(self, key, label, value, fmt=None, note=None, editable=True):
        ws = self.ws
        if self.row == 4:
            section(ws, 3, "PARÁMETROS DEL CRITERIO (editables en celeste)", 13)
        r = self.row
        put(ws, f"B{r}", label, "label")
        isf = isinstance(value, str) and value.startswith("=")
        put(ws, f"D{r}", value, "crit" if (editable and not isf) else "calc", fmt)
        if note:
            put(ws, f"E{r}", note, "note")
        self.p[key] = f"$D${r}"
        self.row += 1

    def header(self):
        ws = self.ws
        self.row += 1
        r = self.row
        for i, h in enumerate(self.HEAD):
            c = ws.cell(r, i + 1, h); c.font = F_HDR; c.fill = FILL_HDR; c.alignment = CENTER; c.border = BORDER
        ws.row_dimensions[r].height = 32
        ws.freeze_panes = ws.cell(r + 1, 3)
        self.row = r + 1
        self._hdr_done = True

    def sec(self, text):
        if not self._hdr_done:
            self.header()
        section(self.ws, self.row, text, 13)
        self.row += 1

    def check(self, param, point, meas, ref=None, kind="rng", lo=None, hi=None, crit="", cl="", ver="VERIFICAR",
              note="", fmt="0.000", dvm=None):
        """kind: dev | rng | gradeL | gradeH | manual | info | eq"""
        if not self._hdr_done:
            self.header()
        ws, r = self.ws, self.row
        self.n += 1
        if self.first is None:
            self.first = r
        self.last = r
        put(ws, f"A{r}", self.n, "calc", "0", align=CENTER)
        put(ws, f"B{r}", param, "calc", align=WRAP)
        put(ws, f"C{r}", point, "link" if isinstance(point, str) and point.startswith("=") else "calc", align=CENTER)
        if kind == "manual" and isinstance(meas, str) and meas.startswith("="):
            put(ws, f"D{r}", meas, "link" if "Datos!" in meas else "calc", fmt, align=CENTER)
        elif kind == "manual":
            put(ws, f"D{r}", meas, "in", align=CENTER)
            dv_list(ws, f"D{r}", dvm or ["CUMPLE", "NO CUMPLE", "OBSERVAR"])
        else:
            put(ws, f"D{r}", meas, "link" if isinstance(meas, str) and "Datos!" in meas else "calc", fmt)
        put(ws, f"E{r}", ref if ref is not None else None, "link" if isinstance(ref, str) and "Datos!" in ref else "calc", fmt)
        put(ws, f"F{r}", None, "calc", "0.00")
        for col, v in (("G", lo), ("H", hi)):
            if v is None:
                put(ws, f"{col}{r}", None, "calc", fmt)
            else:
                isf = isinstance(v, str) and v.startswith("=")
                put(ws, f"{col}{r}", v, "calc" if isf else "crit", fmt)
        D, E, F, G, H = (f"D{r}", f"E{r}", f"F{r}", f"G{r}", f"H{r}")
        if kind == "dev":
            ws[F].value = f'=IF(OR({D}="",{E}="",{E}=0),"",({D}-{E})/{E}*100)'
            res = f'=IF({F}="","—",IF(AND(OR({G}="",{F}>={G}),OR({H}="",{F}<={H})),"CUMPLE","NO CUMPLE"))'
        elif kind == "rng":
            ws[F].value = f'=IF(OR({D}="",{E}=""),"",{D}-{E})'
            res = f'=IF({D}="","—",IF(AND(OR({G}="",{D}>={G}),OR({H}="",{D}<={H})),"CUMPLE","NO CUMPLE"))'
        elif kind == "gradeL":
            ws[F].value = f'=IF(OR({D}="",{E}=""),"",{D}-{E})'
            res = f'=IF({D}="","—",IF({D}<={G},"CUMPLE",IF({D}<={H},"OBSERVAR","NO CUMPLE")))'
        elif kind == "gradeH":
            ws[F].value = f'=IF(OR({D}="",{E}=""),"",{D}-{E})'
            res = f'=IF({D}="","—",IF({D}>={G},"CUMPLE",IF({D}>={H},"OBSERVAR","NO CUMPLE")))'
        elif kind == "manual":
            res = f'=IF({D}="","—",{D})'
        elif kind == "info":
            res = f'=IF({D}="","—","INFORMATIVO")'
        elif kind == "eq":
            res = f'=IF(OR({D}="",{E}=""),"—",IF({D}={E},"CUMPLE","NO CUMPLE"))'
        else:
            raise ValueError(kind)
        put(ws, f"I{r}", res, "calc", bold=True, align=CENTER)
        put(ws, f"J{r}", crit, "calc", align=WRAP)
        put(ws, f"K{r}", cl, "calc", align=WRAP)
        c = put(ws, f"L{r}", ver, "calc", align=CENTER)
        c.font = F_WARN if ver == "VERIFICAR" else Font(name=FN, size=10, color="006100", bold=True)
        put(ws, f"M{r}", note, "calc", align=WRAP)
        self.row += 1
        return r

    def finish_cf(self):
        ws = self.ws
        if self.first is None:
            return
        rng = f"I{self.first}:I{self.last}"
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"CUMPLE"'], fill=PatternFill("solid", bgColor="C6EFCE"), font=Font(name=FN, bold=True, color="006100")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"NO CUMPLE"'], fill=PatternFill("solid", bgColor="FFC7CE"), font=Font(name=FN, bold=True, color="9C0006")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"OBSERVAR"'], fill=PatternFill("solid", bgColor="FFEB9C"), font=Font(name=FN, bold=True, color="9C5700")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"INFORMATIVO"'], fill=PatternFill("solid", bgColor="E7E6E6"), font=Font(name=FN, bold=True, color="595959")))

    def note_row(self, text):
        if not self._hdr_done:
            self.header()
        c = put(self.ws, f"B{self.row}", text, "note")
        self.row += 1


def finalize(book, path):
    for n in book.norms:
        n.finish_cf()
    book.finish(path)
