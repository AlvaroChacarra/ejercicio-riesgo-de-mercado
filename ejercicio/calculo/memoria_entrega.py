"""Genera la memoria de cinco páginas a partir del contraste y de la auditoría."""
import argparse
import csv
from datetime import date
import json
from pathlib import Path

import matplotlib as mpl
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

NAVY, INK = "#133655", "#23364A"
GREY, TEAL, GRID = "#465F74", "#006B67", "#BDCDD5"
W, H = A4
X, END = 45, W-45
WIDTH = END-X


def fuentes():
    for directorio, regular, negrita in [
        (".", "Lato-Regular.ttf", "Lato-Bold.ttf"),
        ("/usr/share/fonts/truetype/artifacts/lato", "Lato_400Regular.ttf", "Lato_700Bold.ttf"),
        ("/usr/share/fonts/truetype/lato", "Lato-Regular.ttf", "Lato-Bold.ttf"),
        ("C:/Windows/Fonts", "arial.ttf", "arialbd.ttf"),
        ("/System/Library/Fonts/Supplemental", "Arial.ttf", "Arial Bold.ttf"),
        ("/usr/share/fonts/truetype/liberation2", "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"),
        ("/usr/share/fonts/truetype/dejavu", "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
    ]:
        if all((Path(directorio)/f).exists() for f in (regular, negrita)):
            for nom, fichero in (("R", regular), ("B", negrita)):
                pdfmetrics.registerFont(TTFont(nom, str(Path(directorio)/fichero)))
            return
    raise FileNotFoundError("Se necesita Lato, Arial, Liberation Sans o DejaVu Sans")


def fmt(x, n=2):
    return f"{x:,.{n}f}".translate(str.maketrans(",.-", ".,−"))


def eur(x):
    return fmt(x)+" €"


def pct(x):
    return fmt(100*x)+" %"


def fecha(s):
    return date.fromisoformat(s).strftime("%d/%m/%Y")


class Memoria:
    def __init__(self, path):
        fuentes()
        self.c = Canvas(str(path), pagesize=A4, pageCompression=1, invariant=1, lang="es-ES")
        self.c.setTitle("Riesgo de mercado | Simulación histórica y cartera con put")
        self.c.setSubject("MEFC 2026 · Resolución de los casos 1 y 2 y nota al comité")
        self.c.setAuthor("MEFC 2026")
        self.n = 0
        self.parser = MathTextParser("path")

    def texto(self, x, y, txt, tam=11, font="R", color=INK, right=False):
        faltan = {c for c in txt if ord(c) not in pdfmetrics.getFont(font).face.charToGlyph}
        if faltan:
            raise ValueError(f'Faltan caracteres en la tipografía {font}: {faltan}')
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font, tam)
        (self.c.drawRightString if right else self.c.drawString)(x, H-y, txt)

    def linea(self, y, color=GRID, ancho=.55, inicio=X, fin=END):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(ancho)
        self.c.line(inicio, H-y, fin, H-y)

    def caja(self, x, y, ancho, alto, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, H-y-alto, ancho, alto, stroke=0, fill=1)

    def pagina(self, bloque, titulo, contexto, cita):
        self.n += 1
        destino = f"p{self.n}"
        self.c.bookmarkPage(destino)
        self.c.addOutlineEntry(bloque+" · "+titulo, destino)
        self.texto(X, 38, "MEFC  2026     /     RIESGO DE MERCADO", 9.2, "B", NAVY)
        self.texto(END, 38, bloque.upper(), 9.2, "B", TEAL, True)
        self.linea(50, NAVY, .85)
        y = 90
        if self.n == 1:
            self.texto(X, 72, "ÍNDICE", 8.7, "B", GREY)
            for i, (x, nombre) in enumerate([(94, "Cartera"), (175, "Valoración"), (269, "Cobertura"),
                                             (370, "Estrés"), (449, "Comité")], start=1):
                self.texto(x, 72, f"0{i}", 9.5, "B", TEAL)
                self.texto(x+17, 72, nombre, 10.1, "R", NAVY)
                self.c.linkRect("", f"p{i}", (x-4, H-79, x+72, H-56), relative=0, thickness=0)
            self.linea(85)
            y += 34
        assert pdfmetrics.stringWidth(titulo, "B", 24.5) <= WIDTH, titulo
        self.texto(X, y, titulo, 24.5, "B", NAVY)
        self.texto(X, y+21, contexto, 10.4, "R", GREY)
        self.y = y+39
        self.linea(788)
        assert pdfmetrics.stringWidth(cita, "R", 9.1) < WIDTH-57
        self.texto(X, 806, cita, 9.1, "R", GREY)
        self.texto(END, 806, f"0{self.n}  /  05", 9.5, "B", TEAL, True)
        self.c.linkRect("Índice", "p1", (END-48, H-812, END+3, H-791), thickness=0)

    def fin(self):
        print(f"Página {self.n}, fin en {self.y:.0f} puntos")
        if self.y > 785:
            raise ValueError(f"Contenido largo en la página {self.n}")
        self.c.showPage()

    def parrafo(self, txt, tam=11.3, salto=15.8, color=INK, fuente="R", despues=7):
        for linea in simpleSplit(txt, fuente, tam, WIDTH):
            self.texto(X, self.y+tam, linea, tam, fuente, color)
            self.y += salto
        self.y += despues

    def clave(self, txt):
        self.parrafo(txt, 14.2, 18.8, NAVY, "B", 9)

    def titulo(self, txt):
        self.y += 8
        self.texto(X, self.y+13, txt, 13.4, "B", TEAL)
        self.y += 23

    def formula(self, latex, tam=15):
        """Compone LaTeX con MathText y mantiene glifos y líneas vectoriales en el PDF."""
        with mpl.rc_context({"mathtext.fontset": "stix"}):
            dibujo = self.parser.parse("$"+latex+"$", dpi=72, prop=FontProperties(size=tam))
        assert dibujo.width < WIDTH-10
        base = self.y+6+dibujo.height-dibujo.depth
        x0 = (W-dibujo.width)/2
        for font, size, code, dx, dy in dibujo.glyphs:
            name = Path(font.fname).stem
            if name not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont(name, font.fname))
            self.texto(x0+dx, base-dy, chr(code), size, name, NAVY)
        for dx, dy, ancho, alto in dibujo.rects:
            self.caja(x0+dx, base-dy-alto, ancho, alto, NAVY)
        self.y += dibujo.height+18

    def tabla(self, cab, filas, proporciones, resalte=(), alto=22, alineado=(0,)):
        assert sum(proporciones) == 100
        self.y += 3
        for i, fila in enumerate([cab]+filas):
            x = X
            for j, (valor, fraccion) in enumerate(zip(fila, proporciones, strict=True)):
                w = WIDTH*fraccion/100
                font = "B" if i == 0 or i in resalte else "R"
                z = 9.8 if i == 0 else 11.1
                assert pdfmetrics.stringWidth(valor, font, z) < w-5, valor
                self.texto(x if j in alineado else x+w, self.y+alto/2+z*.34,
                           valor, z, font, GREY if not i else NAVY if i in resalte else INK, j not in alineado)
                x += w
            self.y += alto
            self.linea(self.y, NAVY if not i else GRID, .75 if not i else .45)
        self.y += 11

    def grafico(self, ventanas):
        eje, fin = X+22, END-8
        self.y += 7
        y = self.y
        t = [date.fromisoformat(f[1]).toordinal() for f in ventanas]
        valores = [float(f[2])/1000 for f in ventanas]

        def px(d):
            return eje+(fin-eje)*(d-t[0])/(t[-1]-t[0])

        def py(v):
            return y+26+(84-v)*1.58

        self.texto(X, y+8, "VaR con put por fecha de cierre de la ventana  ·  miles de euros", 10, "B", GREY)
        for v in (40, 60, 80):
            self.linea(py(v), GRID, .5, eje, fin)
            self.texto(eje-7, py(v)+3, str(v), 9, "R", GREY, True)
        for year in (2009, 2013, 2017, 2021, 2026):
            self.texto(px(date(year,1,1).toordinal())-10, y+128, str(year), 9, "R", GREY)
        p = self.c.beginPath()
        for i, (d, v) in enumerate(zip(t, valores)):
            (p.moveTo if i == 0 else p.lineTo)(px(d), H-py(v))
        self.c.setLineWidth(1)
        self.c.setStrokeColor(HexColor(NAVY))
        self.c.drawPath(p)
        k = valores.index(max(valores))
        x, h = px(t[k]), py(valores[k])
        self.c.setFillColor(HexColor(TEAL))
        self.c.circle(x, H-h, 3.3, fill=1, stroke=0)
        self.c.setStrokeColor(HexColor(TEAL))
        self.c.line(x, H-h, x+12, H-h+12)
        self.texto(x+15, h-10, fecha(ventanas[k][1])+"   ·   "+fmt(valores[k]), 9.5, "B", TEAL)
        self.y += 143


def generar(ejecucion, auditoria, salida):
    def json_de(p):
        return json.loads(p.read_text(encoding="utf-8"))
    resultados = json_de(ejecucion/"recalculo.json")
    contraste, pruebas = json_de(ejecucion/"contraste.json"), json_de(auditoria)
    with (ejecucion/"ventanas_estres.csv").open(encoding="utf-8-sig") as file:
        ventanas = list(csv.reader(file, delimiter=";"))[1:]
    a, b = resultados["caso1"], resultados["caso2"]
    con, sin = a["con_danone"], a["sin_danone"]
    mc = contraste["revaloracion"]
    base, rho, extremo = [mc[k]["mc"] for k in ("Base", "Rho", "Estres")]
    v0, dgv, lineal = b["v0"], b["var_dgv"], b["var_primer_orden"]
    est, solo = b["estres"], b["estres_solo_acciones"]
    pnl, neto = b["pnl_adverso"], b["pnl_adverso_total"]
    limite = b["limite"]
    riesgo = "15 de mayo de 2026     ·     99 % de confianza     ·     10 sesiones de mercado"
    m = Memoria(salida)
    diferencia = con["var"]-sin["var"]
    aporte = con["aportaciones"]["Danone"]
    m.pagina("Caso 1   /   Simulación histórica", "¿Cuánto riesgo añade el corto de Danone?",
             "Una sesión     ·     95 % de confianza     ·     Pérdidas en euros",
             "Excel 1     Resultados B1:C8 y B17:D18     /     Escenarios L9:R496     /     Cuantiles C7:G24")
    m.clave(f"El corto eleva el VaR en {eur(diferencia)}, hasta {eur(con['var'])}.")
    m.parrafo("La cartera incluye un corto de un millón de euros en Danone. Para aislar su efecto, repetimos los mismos 488 escenarios diarios sin esa posición.")
    m.tabla(["Cartera", "Factores", "VaR (€)", "VaR divisa (€)", "EaR (€)", "EaR / VaR", "ES (€)"],
            [[nombre, str(c["factores"]), fmt(c["var"]), fmt(c["var_fx"]), fmt(c["ear"]), fmt(c["ratio"],4), fmt(c["es"])]
             for nombre, c in [("Con Danone", con), ("Sin Danone", sin)]],
            [17, 10, 14, 17, 15, 13, 14], (1,))
    m.titulo("De los precios a la pérdida de un día")
    m.parrafo(f"Descontamos cada flujo del bono a cinco años con el tipo cupón cero de su plazo. Con un cupón anual del 3 %, el valor de mercado de un millón de euros implica un nominal de {eur(a['nominal_bono'])}. A los cinco tipos se suman EURUSD, Apple y Danone.")
    m.parrafo("Aplicamos cambios diarios absolutos en tipos y relativos en acciones y divisa. Para aislar el riesgo de cambio solo movemos EURUSD al convertir el efectivo y Apple, de 1.078.300 USD cada uno.")
    m.titulo("Qué dos escenarios fijan el VaR")
    m.parrafo("De mayor a menor pérdida, el corte está en el puesto (488 + 1) × 5 % = 24,45. Los puestos 24 y 25 corresponden a los pares de filas 233–234 y 187–188 de Series.")
    def cifra(x):
        return fmt(x).replace(",", "{,}").replace(".", r"\,")
    p, q = contraste["historico"]["perdidas"]
    m.formula(r"\mathrm{VaR}_{95\%}=0{,}55\times "+cifra(p)+r"+0{,}45\times "+cifra(q)+r"="+cifra(con["var"])+r"\ \mathrm{EUR}")
    m.parrafo("El ES promedia las 24 pérdidas superiores al VaR. El EaR es el percentil 95 del resultado diario.")
    m.titulo("Riesgo individual y aportación al VaR")
    m.tabla(["Posición", "VaR individual (€)", "Aportación (€)"],
            [[k, fmt(v),fmt(con["aportaciones"][k])] for k,v in con["var_individual"].items()],
            [40,30,30], alto=20)
    m.parrafo(f"Apple tiene el mayor VaR individual y el bono, el menor. Con los pesos del cuantil, Danone aporta {eur(aporte)}. Retirar el corto cambia los días de corte y compensa {eur(aporte-diferencia)} del aporte.")
    m.fin()

    m.pagina("Caso 2a   /   Valoración", "¿Cómo protege la put a la cartera?", riesgo,
             "Excel 2     Modelo C7:G34     /     Cambios D9:F511     /     Calibracion C12:E14     /     DGV C7:C18")
    m.clave(f"La put reduce la exposición inicial de 30.000 a {fmt(30000*(1+b['delta']),0)} acciones equivalentes de BBVA. Cuando la acción cae, la protección aumenta.")
    v = b["valor_inicial"]
    m.tabla(["Instrumento", "Unidades", "Precio (€)", "Valor (€)"],
            [["BBVA","30.000",fmt(b["spot_bbva"],3),fmt(v["BBVA"])],
             ["Telefónica","50.000",fmt(b["spot_telefonica"],3),fmt(v["Telefónica"])],
             ["Put europea sobre BBVA","30.000",fmt(b["put_unitaria"],6),fmt(v["Put BBVA"])],
             ["Total","","",fmt(v0)]], [40,16,19,25], (4,), 20)
    m.parrafo("Valoramos cada put europea con Black–Scholes a seis meses, con precio de ejercicio de 18,875 €, volatilidad del 31,807 %, tipo continuo del 3 % y dividendo cero.")
    m.formula(r"P_0=K e^{-rT}\Phi(-d_2)-S_0\Phi(-d_1)\qquad d_1=0{,}17915\quad d_2=-0{,}04576")
    m.parrafo(f"La delta de cada put es {fmt(b['delta'],5)}. Su gamma positiva ({fmt(b['gamma'],5)}) hace que la delta sea más negativa al caer BBVA. La vega de la posición es {eur(300*b['vega'])} por punto de volatilidad.")
    m.titulo("De las sensibilidades al resultado de la cartera")
    m.parrafo("Usamos 503 cambios diarios. Sumamos los de volatilidad y aproximamos los rendimientos simples de BBVA (x) y Telefónica (y) a diez sesiones por la suma de sus rendimientos diarios.")
    m.parrafo("Suponemos normalidad conjunta, media cero, independencia entre días y covarianza estable. En diez sesiones, la covarianza se multiplica por diez y las desviaciones típicas por √10. Las correlaciones se mantienen.")
    m.formula(r"\Delta V\ \simeq\ c+a\,x+b\,y+v\,\Delta\sigma+\frac{30\,000}{2}\,\Gamma\,(S_0 x)^2",16)
    m.parrafo(f"Los coeficientes a y b son las exposiciones netas en euros y v es la vega. Restar diez días naturales al plazo de la put, sin mover el mercado, aporta c = {eur(b['tiempo_eur'])}.")
    m.titulo("Cuánto cuesta ignorar la convexidad")
    m.parrafo("Para cada x, el resultado es normal. Integramos sobre x y calculamos el percentil del 1 % a diez sesiones. Repetimos sin el término cuadrático para aislar la gamma.")
    m.tabla(["Método", "VaR (€)", "% del valor inicial"],
            [["Primer orden, con delta y vega",fmt(lineal),pct(lineal/v0)],
             ["Delta-gamma-vega (DGV)",fmt(dgv),pct(dgv/v0)]], [52,22,26], (2,))
    m.parrafo(f"Omitir la gamma eleva el VaR en {eur(lineal-dgv)}, el {pct((lineal-dgv)/v0)} del valor inicial.")
    m.fin()

    m.pagina("Casos 2a y 2b   /   Monte Carlo", "¿Cuánto riesgo queda con la cobertura?", riesgo,
             "Excel 2     Sorteos F10:U11     /     MonteCarlo C7:H24     /     Calibracion F19:H26     /     PlantillaResultados C15")
    sin_put = pruebas["caso2"]["contrastes_mc_2_millones"]["mercado_reciente_sin_put"]["var"]
    m.clave(f"Al revalorar la opción en cada escenario, el VaR cae un {pct(1-base/sin_put)} frente a la cartera de acciones. La exposición a Telefónica sigue abierta.")
    m.titulo("2a     Revaloración completa")
    m.tabla(["Cartera", "VaR a diez sesiones (€)", "Diferencia (€)"],
            [["Solo acciones",fmt(sin_put),"—"],["Acciones y put",fmt(base),fmt(base-sin_put)]],
            [40,34,26],(2,),24)
    m.parrafo("Generamos dos millones de vectores de tres normales independientes con semilla 42. La matriz de Cholesky L introduce las volatilidades y correlaciones del horizonte de diez sesiones.")
    m.formula(r"Z\sim\mathcal{N}(0,I_3),\qquad (x,y,\Delta\sigma)^{\mathsf{T}}=LZ,\qquad LL^{\mathsf{T}}=10\,\widehat{\Sigma}_{\mathrm{diaria}}")
    m.parrafo("Actualizamos ambas acciones y la volatilidad, revaloramos la put con el plazo restante y restamos el valor inicial de la cartera. Ordenamos los resultados de menor a mayor.")
    m.parrafo("El percentil del 1 % ocupa el puesto 20.000,01. Excel revalora los sorteos que ocupan los puestos 20.000 y 20.001 y pondera sus pérdidas al 99 % y al 1 %, respectivamente.")
    m.titulo("Qué explica la diferencia con el método paramétrico")
    lo, hi = mc["Base"]["ic95"]
    integ = mc["Base"]["integrado"]
    m.parrafo(f"El VaR simulado supone el {pct(base/v0)} de la cartera y queda {eur(dgv-base)} por debajo del DGV. Para explicar esa brecha integramos la revaloración completa sin sorteos, bajo el mismo modelo de mercado.")
    m.tabla(["Comparación", "Diferencia (€)", "Qué mide"],
            [["DGV frente a integración",fmt(dgv-integ),"Aproximación de la put"],
             ["Integración frente a Monte Carlo",fmt(integ-base),"Muestreo aleatorio"]],
            [42,23,35],alineado=(0,),alto=23)
    m.parrafo(f"La integración arroja {eur(integ)}, dentro del intervalo del 95 % de la simulación ({eur(lo)} a {eur(hi)}). Este intervalo mide la precisión del muestreo con los parámetros fijados.")
    m.titulo("2b     ¿Qué cambia al elevar la correlación?")
    m.parrafo(f"Subir la correlación de {fmt(b['correlacion'][0][1],5)} a 0,90 eleva el VaR a {eur(rho)}, un {pct(rho/base-1)} más. La cartera sigue larga en los dos valores y pierde diversificación cuando tienden a moverse en la misma dirección.")
    m.parrafo(f"Mantenemos los sorteos, las volatilidades y las dos correlaciones con el cambio de volatilidad. El autovalor mínimo de la nueva matriz es {fmt(min(b['autovalores_090']),5)}, suficiente para aplicar Cholesky.")
    m.fin()

    m.pagina("Casos 2c y 2d   /   Estrés", "¿Qué ocurre en un mercado adverso?",
             "Cartera del 15 de mayo de 2026     ·     VaR al 99 % a diez sesiones     ·     Escenario a diez días naturales",
             "Excel 2     Ventanas B9:G4451     /     Estres C7:G22     /     DGV D16     /     Adverso C6:H17")
    m.clave(f"Con la covarianza de 2020–2021, el VaR sube a {eur(est['var'])}. Supone el {pct(est['var']/v0)} de la cartera y supera en un {pct(est['var']/dgv-1)} al DGV reciente.")
    m.titulo("2c     La ventana de mayor riesgo")
    m.parrafo("Recorremos 4.443 ventanas de 252 sesiones. En cada una estimamos la covarianza con sus 251 cambios internos y recalculamos el VaR delta-gamma-vega. Al mantener las posiciones, precios y sensibilidades actuales, aislamos el efecto del mercado histórico.")
    m.grafico(ventanas)
    margen = b["controles_ventanas"]["margen_segunda_eur"]
    m.parrafo(f"El máximo corresponde al periodo del {fecha(est['inicio'])} al {fecha(est['fin'])}. Desplazar la ventana una sesión atrás reduce el VaR en solo {eur(margen)}. Con revaloración completa en la ventana ganadora, Monte Carlo estima {eur(extremo)}.")
    m.parrafo(f"Sin la put, el máximo pasa al periodo del {fecha(solo['inicio'])} al {fecha(solo['fin'])} y alcanza {eur(solo['var'])}. La primera ventana queda tercera. Conservamos el 10,464 % del 09/09/2022. En una prueba aparte, sustituirlo por la media de los días contiguos (34,2015 %) deja intacto el máximo con put.")
    m.titulo("2d     Pérdida ante una caída simultánea")
    m.tabla(["Posición","Movimiento","Resultado (€)"],
            [["BBVA","Precio −18 %",fmt(pnl["BBVA"])],
             ["Telefónica","Precio −12 %",fmt(pnl["Telefónica"])],
             ["Put de BBVA","BBVA −18 % y volatilidad +10 puntos","+"+fmt(pnl["Put BBVA"])],
             ["Cartera","",fmt(neto)]], [25,50,25],(4,),22,(0,1))
    fija = pruebas["caso2"]["pnl_adverso_alternativas_volatilidad"]["0"]
    m.parrafo(f"La put compensa el {pct(pnl['Put BBVA']/(pnl['Put BBVA']-neto))} de la caída en acciones. De esa protección, {eur(neto-fija)} proceden de la subida de volatilidad del 31,807 % al 41,807 %, frente al mismo escenario con volatilidad constante.")
    m.parrafo(f"La pérdida supera el VaR habitual en {eur(-neto-base)}. El VaR sitúa el umbral del 1 % de peores resultados. El escenario mide una pérdida concreta sin asignarle una probabilidad.")
    m.fin()

    m.pagina("Caso 2e   /   Nota al Comité de Riesgos", "Mantener la cartera y revisar la cobertura",
             "15 de mayo de 2026     ·     BBVA, Telefónica y put europea sobre BBVA",
             "Excel 2     Modelo C28:C30     /     MonteCarlo H9:H11     /     Adverso C15:H17 y C24:G24")
    m.clave(f"El VaR a diez sesiones consume el {pct(base/limite)} del límite. Sin las puts, el riesgo estimado se duplicaría.")
    m.titulo("Medida de control")
    m.parrafo(f"Para esta cartera de {eur(v0)}, proponemos medir el consumo con el VaR al 99 % por Monte Carlo. Revalorar las 30.000 puts en cada escenario permite recoger cómo varía la protección al cambiar conjuntamente el precio de BBVA, su volatilidad y el plazo restante.")
    m.tabla(["Indicador", "Importe (€)", "% del límite"],
            [["Límite de VaR",fmt(limite),"100,00 %"],
             ["VaR habitual",fmt(base),pct(base/limite)],
             ["Margen disponible",fmt(limite-base),pct(1-base/limite)]],[52,24,24],(2,),26)
    m.parrafo("El límite se aplica al VaR habitual. Las pérdidas efectivas pueden superarlo si coinciden movimientos extremos en las dos acciones.")
    m.titulo("Dónde se concentra el riesgo")
    m.parrafo(f"La cobertura reduce la exposición inicial a BBVA a unas {fmt(30000*(1+b['delta']),0)} acciones equivalentes. Las 50.000 acciones de Telefónica siguen expuestas. Con una correlación de 0,90 entre las dos acciones, el VaR sube a {eur(rho)}.")
    baja = pruebas["caso2"]["pnl_adverso_alternativas_volatilidad"]["-0.1"]
    m.parrafo(f"Si BBVA cae un 18 % y Telefónica un 12 %, el resultado depende también de la volatilidad implícita de BBVA. Una subida de diez puntos limita la pérdida a {eur(-neto)}. Una bajada de diez puntos la eleva a {eur(-baja)}.")
    m.titulo("Seguimiento propuesto")
    m.parrafo(f"Cada día contrastaremos el VaR de gestión con el método delta-gamma-vega a diez sesiones. Hoy difieren en {eur(dgv-base)}. En la ventana de estrés de 2020–2021, el VaR por revaloración sube a {eur(extremo)} frente a {eur(est['var'])} por el método paramétrico. Si la brecha se amplía, revisaremos las sensibilidades antes de aumentar la exposición.")
    m.parrafo("La normal conjunta y la independencia entre sesiones pueden infravalorar caídas persistentes. Compararemos el VaR con las pérdidas realizadas y repetiremos las pruebas de estrés cuando cambie la dependencia entre las acciones.")
    m.parrafo(f"Antes del vencimiento compararemos el coste de renovar la cobertura con el riesgo de dejarla expirar. Hoy, mantener solo las acciones supondría un VaR de {eur(sin_put)}.", fuente="B", color=NAVY)
    m.fin()
    m.c.save()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ejecucion", type=Path, help="Carpeta creada por contrastar.py")
    p.add_argument("salida", type=Path)
    args = p.parse_args()
    generar(args.ejecucion, args.ejecucion/"auditoria.json", args.salida)
