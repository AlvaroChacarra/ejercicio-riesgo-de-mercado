"""Genera la memoria de cinco páginas a partir del contraste y de la auditoría."""
import argparse
import csv
from datetime import date
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

NAVY, BLUE, PALE, INK = "#004481", "#1464A5", "#EAF4FB", "#23364A"
GREY, TEAL, GRID, WHITE = "#465F74", "#006452", "#C9DAE6", "#FFFFFF"
W, H = A4
X, END = 40, W-40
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

    def pagina(self, seccion, titulo, contexto, cita):
        self.n += 1
        self.c.bookmarkPage("p"+str(self.n))
        self.c.addOutlineEntry(seccion+" · "+titulo, "p"+str(self.n))
        self.linea(26, NAVY, 2.4)
        self.texto(X, 44, "MEFC 2026    /    RIESGO DE MERCADO", 9.2, "B", NAVY)
        self.texto(END, 44, seccion, 10, "B", BLUE, True)
        self.texto(X, 80, titulo, 23.5, "B", NAVY)
        self.texto(X, 100, contexto, 10.4, "R", GREY)
        self.linea(114)
        self.y = 126
        self.linea(792)
        assert pdfmetrics.stringWidth(cita,"R",9.1)<WIDTH-38, cita
        self.texto(X, 810, cita, 9.1, "R", GREY)
        self.texto(END, 810, f"{self.n} / 5", 9.5, "B", NAVY, True)

    def fin(self):
        print(f"Página {self.n}, fin del contenido en {self.y:.0f} puntos")
        if self.y > 791:
            raise ValueError(f"Contenido demasiado largo en la página {self.n}")
        self.c.showPage()

    def parrafo(self, txt, tam=11, salto=14.5, color=INK, fuente="R", despues=6):
        for linea in simpleSplit(txt, fuente, tam, WIDTH):
            self.texto(X, self.y+tam, linea, tam, fuente, color)
            self.y += salto
        self.y += despues

    def clave(self, txt):
        self.parrafo(txt, 13.5, 17.4, NAVY, "B", 12)

    def titulo(self, txt):
        self.y += 6
        self.texto(X, self.y+12, txt, 13, "B", BLUE)
        self.y += 20

    def formula(self, txt):
        tam = min(11.5, 11.5*(WIDTH-24)/pdfmetrics.stringWidth(txt, "B", 11.5))
        self.caja(X, self.y+1, WIDTH, 26, PALE)
        self.texto(X+10, self.y+18.6, txt, tam, "B", NAVY)
        self.y += 34

    def tabla(self, cab, filas, proporciones, resalte=(), alto=20, alineado=(0,)):
        assert sum(proporciones) == 100
        for i, fila in enumerate([cab]+filas):
            bold = i == 0 or i in resalte
            if bold:
                self.caja(X, self.y, WIDTH, alto, NAVY if i == 0 else PALE)
            x = X
            for j, (valor, fraccion) in enumerate(zip(fila, proporciones, strict=True)):
                w = WIDTH*fraccion/100
                font = "B" if bold else "R"
                z = 10.1 if i == 0 else 10.6
                z = min(z, (w-15)*z/max(1, pdfmetrics.stringWidth(valor, font, z)))
                assert z > 8.6, valor
                self.texto(x+8 if j in alineado else x+w-8, self.y+alto/2+z*.345,
                           valor, z, font, WHITE if not i else NAVY if bold else INK, j not in alineado)
                x += w
            self.y += alto
            self.linea(self.y)
        self.y += 7

    def grafico(self, ventanas):
        eje = X+25
        ancho = END-eje-10
        y = self.y
        t = [date.fromisoformat(f[1]).toordinal() for f in ventanas]
        valores = [float(f[2])/1000 for f in ventanas]
        def px(d):
            return eje+ancho*(d-t[0])/(t[-1]-t[0])
        def py(v):
            return y+17+(90-v)*.94
        self.texto(X, y+8, "VaR con put por fecha de cierre de la ventana · miles de euros", 9.6, "B", GREY)
        for v in (20, 40, 60, 80):
            self.linea(py(v), GRID, .45, eje, END-10)
            self.texto(eje-6, py(v)+3, str(v), 8.8, "R", GREY, True)
        for year in (2009, 2013, 2017, 2021, 2026):
            self.texto(px(date(year,1,1).toordinal())-9, y+110, str(year), 9, "R", GREY)
        p = self.c.beginPath()
        for i, (d, v) in enumerate(zip(t, valores)):
            (p.moveTo if i == 0 else p.lineTo)(px(d), H-py(v))
        self.c.setLineWidth(.9)
        self.c.setStrokeColor(HexColor(BLUE))
        self.c.drawPath(p)
        k = valores.index(max(valores))
        x, h = px(t[k]), py(valores[k])
        self.c.setFillColor(HexColor(TEAL))
        self.c.circle(x, H-h, 3.2, fill=1, stroke=0)
        self.c.setStrokeColor(HexColor(TEAL))
        self.c.line(x, H-h, x+12, H-h+9)
        self.texto(x+15, h-7, fecha(ventanas[k][1])+"   ·   "+fmt(valores[k]), 9.4, "B", TEAL)
        self.y += 120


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
    riesgo = "15/05/2026     /     99 % de confianza     /     10 sesiones de mercado     /     10 días menos de plazo en la put"
    m = Memoria(salida)
    m.pagina("CASO 1    /    SIMULACIÓN HISTÓRICA", "El efecto del corto de Danone",
             "Una sesión   ·   Confianza del 95 %   ·   489 niveles históricos   ·   Pérdidas en euros",
             "Excel 1   /   Resultados!B1:B8 y C7:C8   ·   Posiciones!F7   ·   Escenarios!L9:R496   ·   Cuantiles!C7:G24 y B36:G37")
    m.clave(f"El corto eleva el VaR en {eur(con['var']-sin['var'])}, de {eur(sin['var'])} a {eur(con['var'])}.")
    m.parrafo("Al bono, al efectivo y a Apple añadimos el corto de 1.000.000 € de Cartera!A5. Mostramos también las tres posiciones del enunciado bajo los mismos movimientos de mercado.")
    medidas = [("1   Factores de riesgo","factores",0), ("2   VaR total (€)","var",2),
               ("3   VaR de divisa (€)","var_fx",2), ("4   EaR total (€)","ear",2),
               ("5   EaR / VaR","ratio",4), ("6   Expected Shortfall (€)","es",2)]
    m.tabla(["Medida","Con Danone","Sin Danone"], [[l,fmt(con[k],n),fmt(sin[k],n)] for l,k,n in medidas],
            [46,27,27], (2,), 18.5)
    m.titulo("De los precios al resultado diario")
    m.parrafo(f"Los ocho factores son cinco tipos cupón cero, EURUSD, Apple y Danone. Descontamos los flujos anuales del bono al 3 % de cupón con los cinco tipos de Series!B2:F2. Para que hoy valga 1.000.000 €, fijamos su nominal en {eur(a['nominal_bono'])}.")
    m.parrafo("Cada par de filas consecutivas da un escenario. A los tipos actuales sumamos la variación histórica dividida por 100. Multiplicamos acciones y divisa por el cociente entre niveles. El P&G es el valor simulado menos el inicial. Para aislar la divisa dividimos los 1.078.300 USD de efectivo y otros tantos de Apple por el nuevo EURUSD, sin mover el precio de Apple.")
    m.titulo("Cómo se obtiene el percentil")
    m.parrafo("Ordenamos los 488 P&G de menor a mayor. El percentil exclusivo del 5 % ocupa el puesto 489 × 0,05 = 24,45. Las filas 233–234 y 187–188 de Series generan las pérdidas de los puestos 24 y 25.")
    p, q = contraste["historico"]["perdidas"]
    m.formula(f"VaR = 0,55 × {fmt(p)} + 0,45 × {fmt(q)} = {eur(con['var'])}")
    m.parrafo("El EaR es el percentil del 95 % del P&G. Como en el ejemplo RVFX de Knop, el Expected Shortfall promedia las 24 pérdidas que superan estrictamente el VaR.")
    m.titulo("7–10    Riesgo individual y aportación a la cartera")
    m.tabla(["Posición","VaR individual (€)","Aportación al VaR (€)"],
            [[k, fmt(val), fmt(con["aportaciones"][k])] for k,val in con["var_individual"].items()],
            [38,29,33], alto=18.5)
    m.parrafo(f"Apple presenta el mayor VaR individual y el bono, el menor. Con los pesos del cuantil, Danone aporta {eur(con['aportaciones']['Danone'])}. Retirar el corto cambia las dos pérdidas que fijan el nuevo VaR.")
    m.fin()

    m.pagina("CASO 2a    /    MÉTODO PARAMÉTRICO", "Por qué importa la convexidad de la put", riesgo,
             "Excel 2    /    PlantillaResultados!C5:D5 y C8:D8    ·    Modelo!C20:G34    ·    Calibracion!C12:E14    ·    DGV!C7:C18")
    m.clave(f"El VaR delta-gamma-vega es {eur(dgv)}. Omitir la convexidad de la put eleva la estimación en {eur(lineal-dgv)}.")
    m.titulo("Valor inicial de la cartera")
    valor = b["valor_inicial"]
    m.tabla(["Instrumento", "Unidades", "Precio (€)", "Valor (€)"],
            [["BBVA", "30.000", fmt(b["spot_bbva"],3), fmt(valor["BBVA"])],
             ["Telefónica", "50.000", fmt(b["spot_telefonica"],3), fmt(valor["Telefónica"])],
             ["Put europea sobre BBVA", "30.000", fmt(b["put_unitaria"],6), fmt(valor["Put BBVA"])],
             ["Cartera", "", "", fmt(v0)]], [39,17,20,24], (4,))
    m.parrafo("En Black–Scholes fijamos el strike en 18,875 €, el precio inicial de BBVA. Cada opción cubre una acción. Usamos volatilidad implícita del 31,807 %, tipo continuo del 3 %, dividendo cero y medio año hasta vencimiento. Al horizonte quedan 0,5 − 10/365 = 0,472603 años.")
    m.formula("Put = K × exp(−rT) × N(−d2) − S × N(−d1)     ·     d1 = 0,179148     ·     d2 = −0,045761")
    m.parrafo(f"N es la distribución acumulada normal estándar. Por put, la delta es {fmt(b['delta'],6)}, la gamma {fmt(b['gamma'],6)} y la vega {fmt(b['vega'],6)} por unidad de volatilidad. La posición neta equivale localmente a {fmt(30000*(1+b['delta']))} acciones de BBVA. Una subida de un punto de volatilidad añade unos {eur(300*b['vega'])}.")
    m.titulo("De 503 cambios diarios a la distribución de pérdidas")
    m.parrafo("De las 504 fechas entre el 24/05/2024 y el 15/05/2026 obtenemos rendimientos simples de BBVA (x) y Telefónica (y), y cambios absolutos de volatilidad (u), todos en decimal. Suponemos una normal conjunta de media cero e independencia temporal. Multiplicamos por diez la covarianza muestral diaria, estimada con divisor 502.")
    aa, bb, vv = b["lineal"]
    m.formula(f"P&G ≈ {fmt(b['tiempo_eur'])} + {fmt(aa)} x + {fmt(bb)} y + {fmt(vv)} u + {fmt(b['cuadratico'])} x²")
    m.parrafo("El término fijo recoge el paso del tiempo. Los coeficientes de x e y son las exposiciones netas en euros y el de u es la vega total. El término cuadrático, ½ × 30.000 × gamma × S² × x², amortigua las caídas de BBVA.")
    m.parrafo("Condicionado a x, el P&G es normal. Excel integra su probabilidad acumulada en 65 puntos y resuelve F(q) = 0,01 con Newton. El VaR es −q. Escalar el VaR diario por √10 ignoraría la distinta evolución de la convexidad y del tiempo.")
    m.titulo("Impacto de la aproximación de primer orden")
    m.tabla(["Cálculo", "Importe (€)", "% del valor inicial"],
            [["Primer orden, con delta, vega y tiempo", fmt(lineal), pct(lineal/v0)],
             ["Delta-gamma-vega", fmt(dgv), pct(dgv/v0)],
             ["Impacto del primer orden (sin gamma − con gamma)", fmt(lineal-dgv), pct((lineal-dgv)/v0)]],
            [52,22,26], (3,), 19)
    m.fin()

    m.pagina("CASOS 2a Y 2b    /    MONTE CARLO", "Revaloración completa y correlación", riesgo,
             "Excel 2    /    PlantillaResultados!C6:D6 y C15    ·    Sorteos!B9:U24    ·    MonteCarlo!C7:H24    ·    Calibracion!C24:H27")
    sin_put = pruebas["caso2"]["contrastes_mc_2_millones"]["mercado_reciente_sin_put"]["var"]
    m.clave(f"Con la put, el VaR baja de {eur(sin_put)} a {eur(base)}. La protección reduce a la mitad el riesgo estimado de las acciones.")
    m.titulo("2a    Cómo se simula la cartera")
    m.parrafo("Generamos dos millones de vectores de tres normales independientes con PCG64 y semilla 42. Para obtener los movimientos de los factores multiplicamos cada vector por la matriz triangular L de Cholesky, que satisface L × transpuesta(L) = 10 × covarianza diaria.")
    m.parrafo("Multiplicamos cada precio por uno más su rendimiento. A la volatilidad le sumamos su cambio absoluto. Revaloramos la put con el plazo residual y restamos a la cartera final su valor inicial. Ningún escenario de la muestra base exigió corregir precios o volatilidades no positivos.")
    m.tabla(["Escenarios", "VaR (€)", "% del valor inicial"],
            [[fmt(n,0), fmt(b["mc"]["base"][f"var_{n}"]), pct(b["mc"]["base"][f"var_{n}"]/v0)]
             for n in (200000,400000,2000000)], [40,28,32], (3,), 20.5)
    id1, id2 = mc["Base"]["ids"]
    m.parrafo(f"Ordenamos el P&G de menor a mayor. El percentil exclusivo del 1 % está en el puesto 20.000,01. Los sorteos {fmt(id1,0)} y {fmt(id2,0)} ocupan los puestos 20.000 y 20.001. Excel revalora ambos desde sus tres normales independientes y pondera las pérdidas.")
    l0, l1 = mc["Base"]["perdidas_corte"]
    m.formula(f"VaR = 0,99 × {fmt(l0,4)} + 0,01 × {fmt(l1,4)} = {eur(base)}")
    m.titulo("El efecto del método y el del muestreo")
    lo, hi = mc["Base"]["ic95"]
    integ = mc["Base"]["integrado"]
    m.parrafo(f"El intervalo binomial del 95 % para el VaR es de {eur(lo)} a {eur(hi)}. Lo delimitan los rangos 19.725 y 20.277. Solo cuantifica el error de simulación para los parámetros y el modelo elegidos.")
    m.parrafo(f"Como control, integramos la revaloración completa sin sorteos. Dados el precio de BBVA y su volatilidad, la distribución condicional de Telefónica permite calcular la probabilidad de pérdida. El VaR resultante es {eur(integ)}.")
    m.formula(f"DGV − Monte Carlo = {eur(dgv-integ)} de aproximación + {eur(integ-base)} de muestreo = {eur(dgv-base)}")
    m.titulo("2b    Correlación de las dos acciones al 90 %")
    m.tabla(["Escenario", "Correlación", "VaR (€)", "Cambio (€)"],
            [["Calibración reciente",fmt(b["correlacion"][0][1],5), fmt(base), "—"],
             ["Correlación elevada", "0,90000", fmt(rho), "+"+fmt(rho-base)]], [36,20,22,22], (2,))
    m.parrafo(f"El VaR sube {eur(rho-base)} ({pct(rho/base-1)}) porque queda exposición positiva a las dos acciones y es más probable que caigan juntas. Conservamos las volatilidades, las correlaciones con el cambio de volatilidad ({fmt(b['correlacion'][0][2],5)} y {fmt(b['correlacion'][1][2],5)}) y las mismas normales independientes. La nueva matriz es definida positiva, con autovalor mínimo {fmt(min(b['autovalores_090']),5)}.")
    m.fin()

    m.pagina("CASOS 2c Y 2d    /    ESTRÉS", "Riesgo histórico y escenario adverso",
             "Cartera del 15/05/2026   ·   VaR al 99 % a diez sesiones   ·   Escenario a diez días naturales",
             "Excel 2    /    PlantillaResultados!C11:D12 y C16    ·    Estres!C7:G22    ·    Ventanas!B9:G4451    ·    Adverso!C6:H17")
    m.clave(f"El VaR estresado alcanza {eur(est['var'])}, el {pct(est['var']/v0)} de la cartera. Supera en un {pct(est['var']/dgv-1)} al VaR paramétrico reciente.")
    m.titulo("2c    Qué ventana genera el mayor VaR")
    m.parrafo("Desplazamos una ventana de 252 sesiones sobre 4.694 fechas. En cada una de las 4.443 ventanas recalculamos la covarianza con 251 cambios internos. Mantenemos las posiciones, precios y griegas actuales y resolvemos de nuevo el cuantil delta-gamma-vega.")
    margen = b["controles_ventanas"]["margen_segunda_eur"]
    seg = contraste["ventanas"]["segunda"]
    m.tabla(["Criterio", "Inicio", "Fin", "VaR (€)"],
            [["Máximo con put",fecha(est["inicio"]),fecha(est["fin"]),fmt(est["var"])],
             ["Segunda con put",fecha(seg[0]),fecha(seg[1]),fmt(est["var"]-margen)],
             ["Máximo solo acciones",fecha(solo["inicio"]),fecha(solo["fin"]),fmt(solo["var"])]],
            [38,20,20,22], (1,), 19)
    m.grafico(ventanas)
    m.parrafo(f"Solo {eur(margen)} separan las dos primeras ventanas. La señal relevante es el periodo de estrés que ambas comparten. Sin la put, la ganadora original pasa al tercer puesto. Con revaloración completa en esa misma ventana, la cartera cubierta arroja un VaR de {eur(extremo)}.")
    m.parrafo("Mantenemos el 10,464 % de volatilidad del 09/09/2022. Sustituirlo por el 34,2015 % medio de sus dos vecinos altera 252 ventanas, pero deja intactos el máximo y sus fechas.")
    m.titulo("2d    Pérdidas y ganancias en el escenario prescrito")
    m.tabla(["Posición", "Movimiento aplicado", "P&G (€)"],
            [["BBVA", "Precio −18 %", fmt(pnl["BBVA"])],
             ["Telefónica", "Precio −12 %", fmt(pnl["Telefónica"])],
             ["Put sobre BBVA", "BBVA −18 % y volatilidad +10 puntos", "+"+fmt(pnl["Put BBVA"])],
             ["Cartera", "Revaloración completa", fmt(neto)]], [26,50,24], (4,), 19, (0,1))
    vol_fija = pruebas["caso2"]["pnl_adverso_alternativas_volatilidad"]["0"]
    m.parrafo(f"La put compensa el {pct(-pnl['Put BBVA']/(pnl['BBVA']+pnl['Telefónica']))} de la caída conjunta de las acciones. Gana valor al caer BBVA y al subir la volatilidad del 31,807 % al 41,807 %. Si esta permaneciese constante, perderíamos {eur(-vol_fija)}.")
    m.parrafo(f"La pérdida supera en {eur(-neto-base)} el VaR habitual. Es compatible con un cuantil del 99 %, que admite pérdidas mayores en la cola. Al escenario concreto no le asignamos una probabilidad.")
    m.fin()

    m.pagina("CASO 2e    /    NOTA AL COMITÉ", "Mantener la cartera y su cobertura",
             "Comité de Riesgos    /    15 de mayo de 2026    /    Acciones de BBVA y Telefónica con put sobre BBVA",
             "Excel 2    /    Adverso!C24:G24    ·    MonteCarlo!H9:H11    ·    Estres!C20    ·    Modelo!C28:C30")
    m.clave(f"El VaR habitual consume el {pct(base/limite)} del límite. Quedan {eur(limite-base)} de holgura. Recomendamos mantener las posiciones y revisar la protección antes del vencimiento.")
    m.titulo("Indicador propuesto para el límite")
    m.parrafo(f"Para la cartera de {eur(v0)}, proponemos el VaR al 99 % a diez sesiones, estimado por Monte Carlo con revaloración completa. Así recogemos cómo cambia el valor de las 30.000 puts cuando se mueven a la vez la acción y su volatilidad y quedan diez días naturales menos de plazo.")
    m.tabla(["Medida", "Euros", "% del límite"], [
        ["Límite de VaR",fmt(limite),"100,00 %"],
        ["VaR habitual",fmt(base),pct(base/limite)],
        ["Holgura",fmt(limite-base),pct(1-base/limite)]], [48,28,24], (2,), 23)
    m.parrafo("Aplicamos el límite al VaR habitual. La holgura mide capacidad disponible bajo este indicador. Una pérdida extrema puede superar el VaR y el propio límite.")
    m.titulo("Qué puede deteriorar la posición")
    m.tabla(["Prueba", "Medida", "Importe (€)"], [
        ["Mayor dependencia entre acciones", "VaR con correlación 0,90", fmt(rho)],
        ["Covarianza de 2020–2021", "VaR paramétrico estresado", fmt(est["var"])],
        ["Caída simultánea de las acciones", "P&G del escenario adverso", fmt(neto)],
        ["Retirada de la protección", "VaR habitual sin put", fmt(sin_put)]],
        [43,35,22], alto=21, alineado=(0,1))
    m.parrafo(f"La put reduce la exposición inicial a BBVA a unas {fmt(30000*(1+b['delta']),0)} acciones equivalentes. Telefónica queda sin cobertura directa. Si ambas acciones caen y la volatilidad implícita también baja diez puntos, la pérdida del escenario aumenta a {eur(-pruebas['caso2']['pnl_adverso_alternativas_volatilidad']['-0.1'])}.")
    m.titulo("Seguimiento y decisión")
    m.parrafo(f"Usaríamos delta-gamma-vega como control diario. Hoy difiere del VaR habitual en {eur(dgv-base)}. En la ventana de estrés, la revaloración completa supera al método paramétrico en {eur(extremo-est['var'])}. Si aumentara la divergencia, revisaríamos las sensibilidades y la calibración antes de ampliar posiciones.")
    m.parrafo("La normal conjunta y la independencia diaria pueden infravalorar saltos y caídas persistentes. Contrastaremos pérdidas realizadas con el VaR y repetiremos el estrés si cambia la dependencia entre acciones. Antes del vencimiento, compararemos el coste de renovar las puts con el riesgo de dejar la posición abierta.")
    m.fin()
    m.c.save()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ejecucion", type=Path, help="Carpeta creada por contrastar.py")
    p.add_argument("salida", type=Path)
    args = p.parse_args()
    generar(args.ejecucion, args.ejecucion/"auditoria.json", args.salida)
