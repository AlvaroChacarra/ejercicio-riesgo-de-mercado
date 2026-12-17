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

NAVY, INK = "#142D42", "#1A2026"
GREY, TEAL, GRID = "#444F57", "#145959", "#B6C1C3"
W, H = A4
X, END = 53, W-53
WIDTH = END-X


def fuentes():
    # Las fuentes de texto y matemáticas están incluidas en la misma dependencia.
    base = Path(mpl.get_data_path()) / "fonts" / "ttf"
    for nombre, fichero in (("R", "STIXGeneral"), ("B", "STIXGeneralBol"),
                            ("I", "STIXGeneralItalic")):
        pdfmetrics.registerFont(TTFont(nombre, str(base / (fichero + ".ttf"))))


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

    def centro(self, y, txt, tam, font="R", color=INK):
        ancho = pdfmetrics.stringWidth(txt, font, tam)
        assert ancho <= WIDTH, txt
        self.texto((W-ancho)/2, y, txt, tam, font, color)

    def pagina(self, bloque, titulo, contexto, cita):
        self.n += 1
        destino = f"p{self.n}"
        self.c.bookmarkPage(destino)
        self.c.addOutlineEntry(bloque+" · "+titulo, destino)
        if self.n == 1:
            self.centro(57, "Riesgo de mercado", 24.5, "B", NAVY)
            self.centro(79, "Máster en Finanzas Cuantitativas    ·    Afi    ·    Diciembre de 2026", 11.6, "I")
            self.linea(94, NAVY, .7)
            self.texto(X, 110, "Índice", 10.2, "B")
            for i, (x, nombre) in enumerate([(109, "Histórico"), (191, "Valoración"), (284, "Simulación"),
                                             (380, "Estrés"), (452, "Comité")], start=1):
                self.texto(x, 110, str(i), 10.4, "B", TEAL)
                self.texto(x+13, 110, nombre, 10.8, "R", NAVY)
                self.c.linkRect("", f"p{i}", (x-4, H-116, x+67, H-96), thickness=0)
            self.linea(118)
            y = 148
            self.texto(X, y, titulo, 18.2, "B", INK)
            self.texto(END, y-1, contexto, 10.8, "I", GREY, True)
            self.y = y+10
        else:
            self.texto(X, 42, "Riesgo de mercado     /     MEFC 2026", 10.2, "I", GREY)
            self.texto(END, 42, bloque, 10.2, "B", GREY, True)
            self.linea(51, NAVY, .65)
            self.centro(87, titulo, 21.3, "B", NAVY)
            self.centro(107, contexto, 11.6, "I", GREY)
            self.y = 126
        self.linea(788)
        assert pdfmetrics.stringWidth(cita, "R", 9.5) < WIDTH-44, cita
        self.texto(X, 806, cita, 9.5, "R", GREY)
        self.texto(END, 806, f"{self.n}  /  5", 10, "B", NAVY, True)
        self.c.linkRect("Índice", "p1", (END-42, H-812, END+3, H-791), thickness=0)

    def fin(self):
        print(f"Página {self.n}, fin en {self.y:.0f} puntos")
        if self.y > 785:
            raise ValueError(f"Contenido largo en la página {self.n}")
        self.c.showPage()

    def parrafo(self, txt, tam=11.65, salto=15.4, color=INK, fuente="R", despues=6):
        for linea in simpleSplit(txt, fuente, tam, WIDTH):
            self.texto(X, self.y+tam, linea, tam, fuente, color)
            self.y += salto
        self.y += despues

    def clave(self, txt):
        self.parrafo(txt, 13.5, 17.5, INK, "B", 10)

    def titulo(self, txt):
        self.y += 7
        self.texto(X, self.y+13, txt, 14.3, "B", NAVY)
        self.y += 22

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
        self.y += dibujo.height+15

    def tabla(self, cab, filas, proporciones, resalte=(), alto=21, alineado=(0,)):
        assert sum(proporciones) == 100
        self.y += 3
        self.linea(self.y, INK, .78)
        for i, fila in enumerate([cab]+filas):
            x = X
            for j, (valor, fraccion) in enumerate(zip(fila, proporciones, strict=True)):
                w = WIDTH*fraccion/100
                font = "B" if i == 0 or i in resalte else "R"
                z = 10.7 if i == 0 else 11.4
                assert pdfmetrics.stringWidth(valor, font, z) < w-5, valor
                self.texto(x if j in alineado else x+w, self.y+alto/2+z*.34,
                           valor, z, font, INK if not i else NAVY if i in resalte else INK, j not in alineado)
                x += w
            self.y += alto
            if i == 0 or i == len(filas):
                self.linea(self.y, INK, .48 if not i else .78)
            elif i+1 in resalte:
                self.linea(self.y, GRID, .45)
        self.y += 10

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
    h = contraste["historico"]
    inc = h["incremental"]
    tipos = h["tipos_1a"]
    cf = contraste["cornish_fisher"]["reciente"]
    sin_put = pruebas["caso2"]["contrastes_mc_2_millones"]["mercado_reciente_sin_put"]["var"]
    def cifra(x):
        return fmt(x).replace(",", "{,}").replace(".", r"\,")
    m.pagina("Caso 1", "1.   Simulación histórica", "Una sesión   ·   Confianza del 95 %",
             "Caso 1    /    Resultados B1:C8    ·    Cuantiles B19:G24 y B36:G37    ·    Sensibilidad B6:H17")
    m.clave(f"El corto de Danone aporta {eur(con['aportaciones']['Danone'])} al VaR de la cartera. Cerrarlo solo reduciría el riesgo en {eur(diferencia)}. ¿De dónde sale la diferencia?")
    m.tabla(["Cartera", "Factores", "VaR (€)", "VaR divisa (€)", "EaR (€)", "EaR / VaR", "ES (€)"],
            [[nombre, str(c["factores"]), fmt(c["var"]), fmt(c["var_fx"]), fmt(c["ear"]), fmt(c["ratio"],4), fmt(c["es"])]
             for nombre, c in [("Con Danone", con), ("Sin Danone", sin)]],
            [17, 10, 14, 17, 15, 13, 14], (1,),20)
    m.titulo("De la cartera a los 488 escenarios")
    m.parrafo(f"El bono a cinco años paga un cupón del 3 %. Con la curva cero actual, un millón de euros de valor de mercado equivale a {eur(a['nominal_bono'])} de nominal. Añadimos 1.078.300 USD en efectivo, otro tanto en Apple y un corto de un millón de euros en Danone.")
    m.parrafo("Revaloramos la cartera con los cambios conjuntos de cada día. En acciones y EURUSD usamos variaciones relativas. Apple duplica la exposición al dólar y, con ella, el VaR de divisa.")
    m.parrafo(f"En tipos usamos cambios absolutos. Cerca de cero, pocos puntos básicos pueden duplicar un tipo. A un año, la mayor subida simulada pasaría de {fmt(tipos['absoluto']['max_pb'])} a {fmt(tipos['relativo']['max_pb'])} pb con cambios relativos.")
    m.titulo("Qué pérdidas determinan el VaR")
    m.parrafo("De peor a mejor, el percentil exclusivo ocupa el puesto (488 + 1) × 5 % = 24,45. Interpolamos las pérdidas 24 y 25, correspondientes a las filas 233–234 y 187–188 de Series.")
    p, q = h["perdidas"]
    m.formula(r"\mathrm{VaR}_{95\%}=0{,}55\times "+cifra(p)+r"+0{,}45\times "+cifra(q)+r"="+cifra(con["var"])+r"\ \mathrm{EUR}",14.3)
    m.parrafo(f"El EaR es el percentil 95 del resultado. El Expected Shortfall (ES) promedia las {con['n_cola']} pérdidas que superan el VaR. Con tan pocos datos, una sesión extrema pesa mucho en esa media.")
    m.titulo("Cuánto aporta cada posición y qué pasa si la retiramos")
    nombres = ["Bono", "Efectivo USD", "Apple", "Danone"]
    m.tabla(["Posición", "VaR individual (€)", "Aportación (€)", "VaR sin el activo (€)", "Incremental (€)"],
            [[n, fmt(con["var_individual"][n]), fmt(con["aportaciones"][n]), fmt(h["var_sin"][i]), fmt(inc[i])]
             for i, n in enumerate(nombres)], [19,21,19,23,18], alto=19)
    m.parrafo(f"Apple tiene el mayor VaR individual y el bono, el menor. La aportación reparte el VaR entre las posiciones usando los mismos dos días y pesos. El incremental resta al VaR actual el de la cartera sin cada posición. Al cerrar Danone cambian los días de corte. Con el bono incluso cambia el signo. Aporta {eur(con['aportaciones']['Bono'])}, pero venderlo elevaría el VaR en {eur(-inc[0])}.")
    m.fin()

    m.pagina("Caso 2a    /    Método paramétrico", "¿Cuánto cuesta ignorar la convexidad de la put?", riesgo,
             "Caso 2    /    Modelo C7:G34    ·    Cambios D9:F511    ·    Calibracion C12:E14    ·    DGV C7:C18")
    m.clave(f"Omitir la gamma sobrestima el VaR en {eur(lineal-dgv)}. Cuando BBVA cae, la put gana sensibilidad y compensa una parte cada vez mayor de la caída.")
    m.titulo("1.   Valor de partida y cobertura efectiva")
    v = b["valor_inicial"]
    m.tabla(["Instrumento", "Unidades", "Precio (€)", "Valor (€)"],
            [["BBVA","30.000",fmt(b["spot_bbva"],3),fmt(v["BBVA"])],
             ["Telefónica","50.000",fmt(b["spot_telefonica"],3),fmt(v["Telefónica"])],
             ["Put europea sobre BBVA","30.000",fmt(b["put_unitaria"],6),fmt(v["Put BBVA"])],
             ["Cartera","","",fmt(v0)]], [40,16,19,25], (4,), 20)
    m.parrafo("Valoramos cada put europea con Black–Scholes a seis meses. El precio de ejercicio es 18,875 €, la volatilidad 31,807 %, el tipo continuo 3 % y el dividendo cero.")
    m.formula(r"P_0=K e^{-rT}\Phi(-d_2)-S_0\Phi(-d_1),\qquad d_1=0{,}17915,\quad d_2=-0{,}04576",14)
    m.parrafo(f"Tenemos una put por acción de BBVA. Como su delta inicial es {fmt(b['delta'],5)}, la exposición neta equivale a {fmt(30000*(1+b['delta']),0)} acciones. La gamma positiva ({fmt(b['gamma'],5)}) hace que la delta se vuelva más negativa al caer BBVA.")
    m.titulo("2.   Del cambio diario al horizonte de riesgo")
    m.parrafo("Estimamos la covarianza con 503 cambios diarios. Sumamos los cambios de volatilidad implícita y aproximamos los rendimientos simples de BBVA (x) y Telefónica (y) por la suma de los diarios. Suponemos normalidad conjunta, media cero, independencia entre sesiones y covarianza estable.")
    m.formula(r"\Sigma_{10}=10\,\Sigma_1,\qquad \sigma_{i,10}=\sqrt{10}\,\sigma_{i,1},\qquad \rho_{ij,10}=\rho_{ij,1}",14)
    m.parrafo(f"La convexidad impide multiplicar el VaR diario por √10. Recalculamos el cuantil a diez sesiones y restamos diez días naturales al plazo de la put. A precios y volatilidad constantes perdemos {eur(-b['tiempo_eur'])}.")
    m.titulo("3.   Qué cambia al permitir que la delta se mueva")
    m.formula(r"\Delta V \simeq c+a\,x+b\,y+v\,\Delta\sigma+\frac{30\,000}{2}\,\Gamma\,(S_0 x)^2",15)
    m.parrafo(f"El término c recoge el tiempo, a y b las exposiciones netas en euros y v la vega ({eur(300*b['vega'])} por punto de volatilidad). Fijado x, el resultado es normal. Integramos la probabilidad sobre x y cambiamos el signo del percentil del 1 % para obtener el VaR delta-gamma-vega (DGV).")
    m.tabla(["Método", "Importe (€)", "% del valor inicial"],
            [["Primer orden, con delta y vega",fmt(lineal),pct(lineal/v0)],
             ["Delta-gamma-vega",fmt(dgv),pct(dgv/v0)],
             ["Impacto de omitir la gamma",fmt(lineal-dgv),pct((lineal-dgv)/v0)]], [52,22,26], (3,),19)
    m.fin()

    m.pagina("Casos 2a y 2b    /    Monte Carlo", "¿Qué parte del riesgo sigue abierta?", riesgo,
             "Caso 2    /    MonteCarlo C7:H24    ·    Sorteos F10:U11    ·    Calibracion F19:H26 y B42:H54    ·    contraste.json")
    m.clave(f"Las puts reducen el VaR un {pct(1-base/sin_put)}. Cubren parte de la caída de BBVA y dejan abierta toda la exposición a Telefónica.")
    m.tabla(["Cartera", "VaR a diez sesiones (€)", "Cambio (€)"],
            [["Solo acciones",fmt(sin_put),"—"],["Acciones y puts",fmt(base),fmt(base-sin_put)]],
            [40,34,26],(2,),23)
    m.titulo("2a.   Revalorar la opción en cada escenario")
    m.parrafo("Simulamos dos millones de escenarios con semilla 42. El factor de Cholesky transforma tres normales independientes en movimientos con la covarianza estimada a diez sesiones.")
    m.formula(r"Z\sim\mathcal{N}(0,I_3),\qquad (x,y,\Delta\sigma)^{\mathsf{T}}=LZ,\qquad LL^{\mathsf{T}}=\Sigma_{10}",15)
    m.parrafo("Actualizamos ambas acciones y la volatilidad. Revaloramos la put con el plazo restante y el precio de ejercicio original. Restamos el valor inicial de la cartera y ordenamos los resultados de peor a mejor.")
    m.parrafo("El percentil del 1 % ocupa el puesto 20.000,01. Excel revalora los escenarios de los puestos 20.000 y 20.001 y pondera sus pérdidas al 99 % y al 1 %, respectivamente.")
    m.titulo("Por qué difieren los métodos")
    lo, hi = mc["Base"]["ic95"]
    integ = mc["Base"]["integrado"]
    m.tabla(["Valoración de la put", "Cálculo del cuantil", "VaR (€)"],
            [["Delta-gamma-vega","Cornish-Fisher",fmt(cf["var"])],
             ["Delta-gamma-vega","Integración condicional",fmt(dgv)],
             ["Completa","Integración numérica",fmt(integ)],
             ["Completa","Monte Carlo",fmt(base)]], [40,38,22],(4,),20,(0,1))
    m.parrafo(f"Con las mismas griegas, Cornish-Fisher corrige el cuantil normal por asimetría y queda {eur(-cf['diferencia'])} por debajo del DGV integrado. Su proximidad al VaR de Monte Carlo es circunstancial.")
    m.parrafo(f"La integración permite aislar dos efectos. De los {eur(dgv-base)} entre DGV y Monte Carlo, {eur(dgv-integ)} corresponden a aproximar la put y {eur(integ-base)} al muestreo.")
    m.parrafo(f"El intervalo de simulación al 95 % va de {eur(lo)} a {eur(hi)}. La valoración completa por integración cae dentro. El intervalo supone que los parámetros estimados son fijos.")
    m.titulo("2b.   ¿Qué pasa si sube la correlación?")
    m.parrafo(f"Elevar la correlación de {fmt(b['correlacion'][0][1],5)} a 0,90 lleva el VaR a {eur(rho)}, un {pct(rho/base-1)} más. Mantenemos las volatilidades, las correlaciones con la volatilidad implícita y los mismos sorteos. El aumento mide la diversificación que perdemos al seguir largos en ambos valores.")
    m.fin()

    m.pagina("Casos 2c y 2d    /    Pruebas de estrés", "¿Cómo responde la cobertura en una caída?",
             "Cartera del 15 de mayo de 2026     ·     VaR al 99 % a diez sesiones",
             "Caso 2    /    Ventanas B9:G4451    ·    Estres C7:G22    ·    DGV D16    ·    Adverso C6:H17")
    m.clave(f"Con la covarianza de 2020–2021, el VaR casi se duplica. En el escenario de caída simultánea, la put compensa el {pct(pnl['Put BBVA']/(pnl['Put BBVA']-neto))} de la pérdida de las acciones.")
    m.titulo("2c.   La ventana de mayor riesgo")
    m.parrafo("Para aislar el efecto del mercado mantenemos la cartera, los precios y las griegas actuales. Para cada una de las 4.443 ventanas de 252 sesiones, estimamos la covarianza con sus 251 cambios internos y recalculamos el VaR DGV.")
    m.grafico(ventanas)
    margen = b["controles_ventanas"]["margen_segunda_eur"]
    m.parrafo(f"El máximo es de {eur(est['var'])} entre el {fecha(est['inicio'])} y el {fecha(est['fin'])}. Supone un {pct(est['var']/dgv-1)} más que el DGV reciente. Mover la ventana una sesión atrás reduce el VaR en solo {eur(margen)}. Importa más el periodo que el día exacto de cierre.")
    m.parrafo(f"Al retirar las puts, el máximo pasa a {eur(solo['var'])} entre el {fecha(solo['inicio'])} y el {fecha(solo['fin'])}. El periodo que más pesaba con las puts queda tercero. La cobertura cambia tanto el nivel de riesgo como el orden de los periodos.")
    m.parrafo("Conservamos la volatilidad original del 09/09/2022 (10,464 %). En una prueba separada, sustituirla por la media de los dos días contiguos (34,2015 %) mantiene el máximo y sus fechas.")
    m.titulo("2d.   BBVA cae un 18 % y Telefónica un 12 %")
    m.parrafo("Revaloramos la put con diez días naturales menos de plazo y diez puntos más de volatilidad implícita, del 31,807 % al 41,807 %.")
    m.tabla(["Posición","Movimiento","Resultado (€)"],
            [["BBVA","Precio −18 %",fmt(pnl["BBVA"])],
             ["Telefónica","Precio −12 %",fmt(pnl["Telefónica"])],
             ["Put de BBVA","Precio de BBVA, volatilidad y plazo","+"+fmt(pnl["Put BBVA"])],
             ["Cartera","",fmt(neto)]], [25,50,25],(4,),20,(0,1))
    fija = pruebas["caso2"]["pnl_adverso_alternativas_volatilidad"]["0"]
    m.parrafo(f"Con la volatilidad inicial, perderíamos {eur(-fija)}. Su subida aumenta el valor de las puts y ahorra {eur(neto-fija)}. La pérdida final supera el VaR habitual en {eur(-neto-base)}. Es un escenario concreto al que no hemos asignado probabilidad.")
    m.fin()

    m.pagina("Caso 2e    /    Comité de Riesgos", "Mantener la cartera y la cobertura de BBVA",
             "Nota al Comité de Riesgos     ·     15 de mayo de 2026     ·     Importes en euros",
             "Caso 2    /    Modelo C28:C30    ·    MonteCarlo H9:H11    ·    Adverso C15:H17 y C24:G24")
    m.clave(f"El VaR consume el {pct(base/limite)} del límite. Hay margen para mantener la cartera incluso si aumenta la correlación. Telefónica sigue sin cobertura directa.")
    m.titulo("Consumo del límite")
    m.parrafo(f"La cartera vale {eur(v0)}. Proponemos calcular cada día el VaR al 99 % a diez sesiones por Monte Carlo. Revalorar las 30.000 puts permite recoger cómo cambia la protección con el precio de BBVA, la volatilidad y el plazo.")
    m.tabla(["Indicador", "Importe (€)", "% del límite"],
            [["Límite de VaR",fmt(limite),"100,00 %"],
             ["VaR habitual",fmt(base),pct(base/limite)],
             ["Margen disponible",fmt(limite-base),pct(1-base/limite)]],[52,24,24],(2,),24)
    m.parrafo("El límite controla el VaR. La pérdida efectiva puede ser mayor.")
    m.titulo("Dónde puede aumentar el riesgo")
    m.parrafo(f"La put reduce la exposición inicial de 30.000 acciones de BBVA al equivalente de {fmt(30000*(1+b['delta']),0)}. Seguimos expuestos a las 50.000 acciones de Telefónica. Sin las puts, el VaR subiría a {eur(sin_put)}.")
    m.tabla(["Entorno de mercado", "VaR por Monte Carlo (€)", "Cambio frente a hoy"],
            [["Mercado reciente",fmt(base),"—"],
             ["Correlación entre acciones de 0,90",fmt(rho),"+"+pct(rho/base-1)],
             ["Covarianza de febrero de 2020 a febrero de 2021",fmt(extremo),"+"+pct(extremo/base-1)]],
            [48,29,23],alto=22)
    baja = pruebas["caso2"]["pnl_adverso_alternativas_volatilidad"]["-0.1"]
    m.parrafo(f"Si BBVA cae un 18 % y Telefónica un 12 %, perderíamos {eur(-neto)} con una subida de diez puntos de volatilidad de BBVA. Si la volatilidad baja diez puntos, perderíamos {eur(-baja)}. La misma caída puede costar {eur(neto-baja)} más.")
    m.titulo("Qué vigilar antes de aumentar la exposición")
    m.parrafo(f"Compararemos a diario el VaR de Monte Carlo con el paramétrico. Hoy difieren en {eur(dgv-base)}. En la ventana de estrés, la diferencia sube a {eur(extremo-est['var'])}. Si vuelve a ampliarse, revisaremos la valoración de la put y sus sensibilidades antes de aumentar el riesgo.")
    m.parrafo("La normalidad y la independencia entre sesiones pueden infravalorar caídas persistentes. Contrastaremos las pérdidas observadas con los umbrales previstos y repetiremos el estrés si cambia la dependencia entre ambas acciones.")
    m.parrafo("Antes del vencimiento, compararemos el coste de renovar las puts con el riesgo de dejar la cartera sin cobertura.", fuente="B")
    m.fin()

    m.c.save()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ejecucion", type=Path, help="Carpeta creada por contrastar.py")
    p.add_argument("salida", type=Path)
    args = p.parse_args()
    generar(args.ejecucion, args.ejecucion/"auditoria.json", args.salida)
