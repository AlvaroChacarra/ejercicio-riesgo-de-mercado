import csv
import json
import sys
from datetime import date
from pathlib import Path

from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


run, output = map(Path, sys.argv[1:])
result = json.loads((run/"resultados.json").read_text(encoding="utf-8"))
audit = json.loads((run/"auditoria.json").read_text(encoding="utf-8"))
c1, c2 = result["caso1"], result["caso2"]
a1, a2 = audit["caso1"], audit["caso2"]
base, alt = c1["con_danone"], c1["sin_danone"]
mc, corr = c2["mc"]["base"], c2["mc"]["rho_090"]
stress, equity, imputed = c2["estres"], c2["estres_solo_acciones"], c2["estres_vol_imputada"]
navy, blue, ink, light = map(colors.HexColor, ("#004481", "#1464A5", "#23364A", "#EAF4FB"))
muted = colors.HexColor("#485F70")
rule = colors.HexColor("#D4DFE4")
normal, bold = "Helvetica", "Helvetica-Bold"
windows_fonts = Path("C:/Windows/Fonts")
if all((windows_fonts / f).is_file() for f in ("arial.ttf", "arialbd.ttf")):
    normal, bold = "Arial", "Arial-Bold"
    pdfmetrics.registerFont(TTFont(normal, str(windows_fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont(bold, str(windows_fonts / "arialbd.ttf")))
    pdfmetrics.registerFontFamily(normal, normal=normal, bold=bold)
styles = {
    "label": ParagraphStyle("label", fontName=bold, fontSize=9, leading=12, textColor=blue, spaceAfter=7),
    "title": ParagraphStyle("title", fontName=bold, fontSize=25, leading=28, textColor=navy, spaceAfter=7),
    "intro": ParagraphStyle("intro", fontName=normal, fontSize=10.5, leading=14, textColor=muted, spaceAfter=9),
    "section": ParagraphStyle("section", fontName=bold, fontSize=12, leading=15, textColor=navy, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", fontName=normal, fontSize=10.7, leading=14.1, textColor=ink, spaceAfter=7),
    "small": ParagraphStyle("small", fontName=normal, fontSize=9, leading=12, textColor=muted, spaceBefore=5),
    "takeaway": ParagraphStyle("takeaway", fontName=bold, fontSize=11, leading=15, textColor=navy,
                               backColor=light, borderPadding=(6, 8, 6, 8), spaceBefore=3, spaceAfter=12),
}
story = []


def es(value, places=2):
    return f"{value:,.{places}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def pct(value):
    return es(value*100) + " %"


def fmt_date(value):
    return date.fromisoformat(value).strftime("%d/%m/%Y")


def window(metric):
    return f"{fmt_date(metric['inicio'])} a {fmt_date(metric['fin'])}"


def p(txt, style="body"):
    story.append(Paragraph(txt, styles[style]))


def header(label, title, summary):
    p(label, "label")
    p(title, "title")
    p(summary, "intro")


def table(rows, widths, numeric_from=1):
    t = Table(rows, colWidths=widths, hAlign="LEFT", repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), bold),
        ("FONTNAME", (0, 1), (-1, -1), normal),
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("TEXTCOLOR", (0, 1), (-1, -1), ink),
        ("FONTSIZE", (0, 0), (-1, -1), 9.2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [light, colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (numeric_from, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 5.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
        ("LINEBELOW", (0, -1), (-1, -1), .5, rule),
    ]))
    story.append(t)
    story.append(Spacer(1, 7))


header("MEFC 2026  /  CASO 1", "Qué cambia al incluir Danone",
       "Simulación histórica de la cartera. Una sesión de riesgo y confianza del 95 %.")
p(f"Incluir el corto eleva el VaR en {es(base['var']-alt['var'])} EUR, "
  f"de {es(alt['var'])} a {es(base['var'])} EUR.", "takeaway")
table([["Indicador", "Con Danone", "Sin Danone"],
       ["Factores de riesgo", "8", "7"],
       ["VaR total (EUR)", es(base["var"]), es(alt["var"])],
       ["VaR por tipo de cambio (EUR)", es(base["var_fx"]), es(alt["var_fx"])],
       ["EaR total (EUR)", es(base["ear"]), es(alt["ear"])],
       ["Ratio EaR/VaR", es(base["ratio"], 4), es(alt["ratio"], 4)],
       ["Expected Shortfall (EUR)", es(base["es"]), es(alt["es"])]], [235, 124, 124])
p("Cartera y escenarios", "section")
p(f"La hoja Cartera añade el corto de Danone de 1.000.000 EUR a las tres posiciones del PDF. "
  f"Lo incluimos provisionalmente. Los ocho factores son cinco nodos de tipos, EURUSD, Apple y Danone. "
  f"El nominal del bono es {es(c1['nominal_bono'])} EUR para un valor inicial de 1.000.000 EUR, con cupón del 3 % y capitalización anual.")
p("Aplicamos 488 movimientos conjuntos entre filas consecutivas, con cambios absolutos de tipos en decimal "
  "y proporcionales en divisa y acciones. El VaR de divisa aísla EURUSD y revalora el efectivo en USD y Apple.")
p("Riesgo por posición", "section")
table([["Posición", "VaR individual (EUR)", "Aportación al VaR (EUR)"]]+
      [[name, es(value), es(base["aportaciones"][name])] for name, value in base["var_individual"].items()],
      [193, 145, 145])
p(f"Apple lidera por VaR individual y el bono es el menor. Danone aporta {es(base['aportaciones']['Danone'])} EUR "
  "al VaR agregado, calculado con las pérdidas por posición en los escenarios que delimitan el percentil y sus pesos. "
  "Retirar el corto cambia también el escenario marginal de la cartera.")
p(f"El nominal alternativo de 1.000.000 EUR apenas cambia el VaR ({es(a1['var_si_nominal_1m'])} EUR). "
  f"Usar shocks entre niveles separados por diez sesiones lo llevaría a {es(a1['sensibilidad_diez_intervalos']['var'])} EUR. "
  "Se mantiene una observación diaria como supuesto provisional.")
p("Fuentes: VaR_Varios-AFI.xlsx, Cartera!A2:A5 y Series!B2:I493. Como en Knop, hoja RVFX, se usa "
  f"PERCENTILE.EXC, EaR en la cola de ganancias y Expected Shortfall sobre los {base['n_cola']} escenarios "
  "con P&amp;G estrictamente inferior al percentil del 5 %. Corrección: Excel 1, Resultados B1:B8 y C7:C8.", "small")
story.append(PageBreak())

header("MEFC 2026  /  CASO 2A Y 2B", "Cuánto riesgo queda con la put",
       "Cartera a 15/05/2026. VaR al 99 % en diez sesiones. La put pierde diez días naturales de plazo.")
contrastes = a2["contrastes_mc_2_millones"]
p(f"El VaR Monte Carlo es {es(mc['var_principal'])} EUR con la put y "
  f"{es(contrastes['mercado_reciente_sin_put']['var'])} EUR para las acciones solas.", "takeaway")
table([["Método", "VaR (EUR)", "% del valor inicial"],
       ["Delta-gamma-vega", es(c2["var_dgv"]), pct(c2["var_dgv"]/c2["v0"])],
       ["Monte Carlo, revaloración completa", es(mc["var_principal"]), pct(mc["var_principal"]/c2["v0"])],
       ["Primer orden (delta y vega)", es(c2["var_primer_orden"]), pct(c2["var_primer_orden"]/c2["v0"])],
       ["Monte Carlo con correlación 0,90", es(corr["var_principal"]), pct(corr["var_principal"]/c2["v0"])]], [228, 143, 112])
p(f"<b>Impacto de omitir gamma.</b> Primer orden menos delta-gamma-vega = +{es(c2['impacto_primer_orden'])} EUR "
  f"(+{pct(c2['impacto_primer_orden']/c2['v0'])} del valor inicial). La put deja una delta neta de "
  f"{es(a2['delta_neto_acciones_bbva'])} acciones equivalentes de BBVA y una vega de {es(a2['vega_eur_por_punto'])} EUR por punto.")
p("Valoración y método", "section")
p(f"50.000 acciones de Telefónica, 30.000 de BBVA y 30.000 puts ATM suman {es(c2['v0'])} EUR. "
  f"Black–Scholes valora la put en {es(c2['put_unitaria'],4)} EUR con strike 18,875 EUR, volatilidad 31,807 %, "
  "tipo continuo del 3 % y dividendo nulo. El plazo pasa de 0,500000 a 0,472603 años.")
p(f"De 504 fechas obtenemos 503 rendimientos simples y cambios absolutos de volatilidad. La normal de media cero usa "
  f"la covarianza diaria por diez. Gamma y el efecto temporal de {es(c2['tiempo_eur'])} EUR impiden escalar el VaR por √10. "
  "El método condicional integra el P&amp;G dado el retorno de BBVA y busca su percentil del 1 % a diez sesiones. "
  "Monte Carlo combina factores por Cholesky y revalora la put por escenario.")
mc_ic = a2["monte_carlo"]["base"]["intervalo_2_millones_95"]
p(f"<b>Control de simulación.</b> Dos millones de escenarios. Intervalo al 95 % del error de simulación: "
  f"{es(mc_ic[0])}–{es(mc_ic[1])} EUR. Con seis sesiones y el mismo plazo residual, el VaR baja a "
  f"{es(contrastes['mercado_seis_sesiones']['var'])} EUR. El suelo de volatilidad del 0,01 % no se activó.")
p(f"<b>2b. Correlación.</b> Subir de 0,15755 a 0,90 eleva el VaR Monte Carlo en "
  f"{es(corr['var_principal']-mc['var_principal'])} EUR. La cartera sigue larga en ambos subyacentes. "
  "El autovalor mínimo es 0,06279. Las volatilidades marginales y las otras correlaciones se conservan.")
p("Corrección: Excel 2, PlantillaResultados C5:D6 y C8:D8. Datos_ejercicio B4:E507 y resultados.json para 2b. "
  "Esquema de Monte Carlo de Cortés, págs. 21–24.", "small")
story.append(PageBreak())

header("MEFC 2026  /  CASO 2C Y 2D", "Qué ocurre bajo estrés",
       "Ventanas históricas de 252 sesiones y escenario adverso de diez días naturales.")
p(f"El VaR estresado es {es(stress['var'])} EUR. El escenario adverso deja una pérdida de "
  f"{es(-c2['pnl_adverso_total'])} EUR tras revalorar la put.", "takeaway")
table([["Criterio", "Ventana ganadora", "VaR (EUR)"],
       ["Cartera con put, serie original", window(stress), es(stress["var"])],
       ["Cartera con put, volatilidad imputada", window(imputed), es(imputed["var"])],
       ["Cartera de solo acciones", window(equity), es(equity["var"])]], [220, 159, 104])
p(f"Ordenamos {es(c2['ventanas'],0)} ventanas de 251 variaciones por VaR delta-gamma-vega con posiciones y griegas fijas. "
  f"La primera ocupa el puesto {c2['rango_solo_acciones_en_ventana_ganadora']} para solo acciones, a "
  f"{es(equity['var']-c2['var_solo_acciones_en_ventana_ganadora'])} EUR del máximo. "
  f"La imputación de 2022 conserva la fecha de la máxima. El VaR por revaloración completa en esa ventana es "
  f"{es(contrastes['ventana_estres_revaloracion_completa']['var'])} EUR.")

with (run/"ventanas_estres.csv").open(newline="", encoding="utf-8-sig") as file:
    rolling = list(csv.DictReader(file, delimiter=";"))
drawing = Drawing(483, 123)
left, bottom, width, height = 37, 21, 429, 73
draw_to = len(rolling)-1
for val in (20, 40, 60, 80):
    y = bottom + height*(val-10)/75
    drawing.add(Line(left, y, left+width, y, strokeColor=rule, strokeWidth=.45))
    drawing.add(String(left-6, y-3, str(val), fontSize=8, fontName=normal, fillColor=muted, textAnchor="end"))
drawing.add(String(left, 109, "VaR estresado con put (miles de EUR)", fontSize=9, fontName=bold, fillColor=navy))
coords = [(left+width*i/draw_to, bottom+height*(float(r["VaR con put EUR"])/1000-10)/75) for i, r in enumerate(rolling)]
drawing.add(PolyLine(coords, strokeColor=blue, strokeWidth=.85))
winner = next(i for i, row in enumerate(rolling) if row["puesto con put"] == "1")
x, y = coords[winner]
drawing.add(Line(x, bottom, x, y, strokeColor=navy, strokeWidth=.6, strokeDashArray=[2,2]))
drawing.add(Circle(x, y, 3, fillColor=navy, strokeColor=colors.white, strokeWidth=.8))
drawing.add(String(x+6, y+1, fmt_date(stress["fin"]), fontSize=8.5, fontName=bold, fillColor=navy))
for year in ["2009", "2013", "2017", "2021", "2026"]:
    i = next((i for i, row in enumerate(rolling) if row["fin"].startswith(year)), draw_to)
    drawing.add(String(left+width*i/draw_to, 7, year, textAnchor="middle", fontSize=8, fontName=normal, fillColor=muted))
story.append(drawing)
p(f"Fecha de fin de ventana. La primera supera a la segunda por {es(c2['controles_ventanas']['margen_segunda_eur'])} EUR. "
  "Corrección: Excel 2, PlantillaResultados C11:D12 y ventanas_estres.csv.", "small")
p("Escenario de diez días naturales", "section")
table([["Posición", "Shock aplicado", "P&G (EUR)"],
       ["Telefónica", "−12 %", es(c2["pnl_adverso"]["Telefónica"])],
       ["BBVA", "−18 %", es(c2["pnl_adverso"]["BBVA"])],
       ["Put BBVA", "BBVA −18 %, volatilidad +10 pp", es(c2["pnl_adverso"]["Put BBVA"])],
       ["Cartera", "Revaloración con plazo reducido", es(c2["pnl_adverso_total"])]], [144, 209, 130])
p(f"La pérdida supera ambos VaR recientes y queda por debajo del estresado. La put compensa parte de la caída. "
  f"Con los mismos shocks de precios y volatilidad constante, la pérdida sería de "
  f"{es(-a2['pnl_adverso_alternativas_volatilidad']['0'])} EUR. El VaR separa el 1 % de pérdidas más altas dentro del "
  "modelo. El escenario fija shocks concretos y puede caer más allá de ese umbral.")
story.append(PageBreak())

header("MEFC 2026  /  CASO 2E", "Nota al comité de riesgos",
       "Cartera de Telefónica, BBVA y puts sobre BBVA al 15 de mayo de 2026.")
p(f"Mantener la cartera. El VaR habitual utiliza el {pct(mc['var_principal']/c2['limite'])} del límite de "
  f"{es(c2['limite'],0)} EUR y deja {es(c2['holgura_limite'])} EUR de holgura.", "takeaway")
table([["Referencia de riesgo", "EUR"],
       ["VaR habitual, Monte Carlo", es(mc["var_principal"])],
       ["VaR Monte Carlo con correlación 0,90", es(corr["var_principal"])],
       ["VaR estresado, delta-gamma-vega", es(stress["var"])],
       ["Pérdida del escenario adverso", es(-c2["pnl_adverso_total"])],
       ["Límite de VaR habitual", es(c2["limite"])]], [354, 129])
p("Medición habitual y controles", "section")
p("Usar revaloración completa por Monte Carlo para recoger la respuesta conjunta de la opción al precio, la volatilidad "
  "y el paso del tiempo. Usar delta-gamma-vega como contraste diario de orden de magnitud y mantener los escenarios adversos "
  "y el VaR estresado en el seguimiento. Revisar la calidad de las series, el P&amp;G realizado frente a las predicciones y la "
  "estabilidad del percentil al aumentar la muestra.")
p("Qué puede elevar las pérdidas", "section")
p(f"La put protege la exposición a BBVA. Sin ella, el VaR reciente con los mismos sorteos sube a "
  f"{es(contrastes['mercado_reciente_sin_put']['var'])} EUR. "
  f"Con las mismas caídas del escenario, la pérdida sube a {es(-a2['pnl_adverso_alternativas_volatilidad']['0'])} EUR con volatilidad "
  f"constante y a {es(-a2['pnl_adverso_alternativas_volatilidad']['-0.1'])} EUR si la volatilidad baja diez puntos. "
  "La protección también se reduce si la put vence sin renovarse.")
p("Límites de la medición", "section")
p("La normal conjunta y la covarianza de la muestra reciente pueden infravalorar colas, saltos y cambios de correlación. "
  "La valoración usa una sola volatilidad a seis meses y no incorpora costes de ejecución ni menor liquidez en ventas forzadas. "
  "Revisar el límite junto con el estrés cuando cambie la cobertura o el régimen de mercado.")
p("Métrica de límite: VaR Monte Carlo al 99 % y diez sesiones. Base de cálculo: v1-03.", "small")


def footer(canvas, doc):
    w, _ = A4
    nombre = ("Caso 1 · Histórico", "2a–2b · VaR reciente", "2c–2d · Estrés y escenario", "2e · Nota al comité")
    if doc.page <= len(nombre):
        destino = f"pagina-{doc.page}"
        canvas.bookmarkPage(destino)
        canvas.addOutlineEntry(nombre[doc.page-1], destino)
    canvas.setStrokeColor(rule)
    canvas.line(56, 44, w-56, 44)
    canvas.setFillColor(muted)
    canvas.setFont(normal, 8)
    canvas.drawString(56, 29, "MEFC 2026  /  Riesgo de mercado")
    canvas.drawRightString(w-56, 29, str(doc.page))


doc = SimpleDocTemplate(str(output), pagesize=A4, topMargin=46, bottomMargin=55,
                        leftMargin=56, rightMargin=56, title="MEFC 2026 - Ejercicio de riesgo de mercado")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
