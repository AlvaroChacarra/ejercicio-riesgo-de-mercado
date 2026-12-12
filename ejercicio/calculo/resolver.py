"""Reproduce los cálculos del MEFC con las fuentes locales y el plan v1."""

import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path
from uuid import uuid4
from warnings import catch_warnings, filterwarnings

import numpy as np
import scipy
from openpyxl import load_workbook
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ndtr, roots_hermitenorm
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
ORIGINALES = ROOT / "resources" / "originales"
FUENTES = {
    "Afi_MEFC_EjercicioRiesgoMercado_2026.pdf": "0cbb72761e57fcf28c20391fc2c39e62929581752e5ebb2a0102f8f463c34e29",
    "VaR_Varios-AFI.xlsx": "c798db7201c22372037f68c42f11bd076b51ee309bda7ff18040b94c38ab3307",
    "MEFC Datos ejercicios riesgo mercado 2026.xlsx": "4b55bc6ca0d72bff0ce39e416a92a76151435766ac74f8a8396cb0961d265f27",
}
# Fuente alternativa verificable en un clon. Solo se leen Cartera, Series y Datos_ejercicio.
COPIAS = ROOT / "ejercicio" / "entrega" / "edicion-v1-05"
HUELLAS_COPIAS = {
    "Caso 1 - VaR histórico.xlsx": "c40ec7f9e6d2403735340d0f89d0a51f36387dc349d8eeb9ce6db01c19b04b93",
    "Caso 2 - Riesgo de mercado.xlsx": "fd894ef14e31c4a873c660a30d98e44eee80c06d6359d6e5ad95fc0c487b0a0b",
}
ACTIVOS = ["Bono", "Efectivo USD", "Apple", "Danone"]
FACTORES = ["Rendimiento BBVA", "Rendimiento Telefónica", "Cambio absoluto volatilidad"]
SEMILLA = 42
MUESTRAS = (200_000, 400_000)
LIMITE = 250_000


def libro(ruta):
    with catch_warnings():
        filterwarnings("ignore", message="Unknown extension is not supported and will be removed")
        return load_workbook(ruta, read_only=True, data_only=True, keep_links=False)


def escribir_csv(salida, nombre, columnas, filas):
    with (salida / nombre).open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(columnas)
        writer.writerows(filas)


def cuantil(muestra, p):
    return float(np.quantile(muestra, p, method="weibull"))


def resumen_historico(pnl, fx):
    total = pnl.sum(axis=1)
    limite = cuantil(total, .05)
    orden = np.sort(total)
    posicion = (len(total) + 1) * .05
    indice = int(posicion)
    fraccion = posicion - indice
    inferior, superior = orden[indice - 1:indice + 1]
    aportes = -(1 - fraccion) * pnl[total == inferior].mean(axis=0)
    aportes -= fraccion * pnl[total == superior].mean(axis=0)
    individual = -np.quantile(pnl, .05, axis=0, method="weibull")
    cola = total[total < limite]
    var, ear, es = -limite, cuantil(total, .95), -float(cola.mean())
    assert es >= var and np.isclose(aportes.sum(), var, atol=1e-8, rtol=0)
    return {
        "factores": 4 + pnl.shape[1], "var": var, "var_fx": -cuantil(fx, .05),
        "ear": ear, "ratio": ear / var if var else None, "es": es, "n_cola": len(cola),
        "var_individual": dict(zip(ACTIVOS, individual.tolist())),
        "aportaciones": dict(zip(ACTIVOS, aportes.tolist())),
        "mayor": ACTIVOS[int(np.argmax(individual))], "menor": ACTIVOS[int(np.argmin(individual))],
        "error_suma_aportaciones": float(aportes.sum() - var),
    }


def caso1(salida, fuente=ORIGINALES / "VaR_Varios-AFI.xlsx"):
    wb = libro(fuente)
    sheet = wb["Series"]
    actual = np.asarray(next(sheet.iter_rows(min_row=2, max_row=2, min_col=2, max_col=9, values_only=True)), dtype=float)
    historico = np.array(list(sheet.iter_rows(min_row=5, max_row=493, min_col=2, max_col=9, values_only=True)))
    assert "Danone" in wb["Cartera"]["A5"].value
    wb.close()
    assert historico.shape == (489, 8)
    historico[:, :5] /= 100
    np.testing.assert_allclose(actual, historico[-1], rtol=0, atol=1e-9)
    tasas = actual[:5] + np.diff(historico[:, :5], axis=0)
    fx, apple, danone = (actual[5:] * historico[1:, 5:] / historico[:-1, 5:]).T
    vencimientos = np.arange(1, 6)
    flujos_unitarios = np.array([.03, .03, .03, .03, 1.03])
    nominal = 1e6 / np.sum(flujos_unitarios / (1 + actual[:5]) ** vencimientos)
    flujos = nominal * flujos_unitarios
    efectivo = 1_078_300
    unidades_apple = 1_078_300 / actual[6]
    unidades_danone = -1e6 / actual[7]
    valor_inicial = np.array([np.sum(flujos / (1 + actual[:5]) ** vencimientos),
                            efectivo / actual[5], unidades_apple * actual[6] / actual[5],
                            unidades_danone * actual[7]])
    np.testing.assert_allclose(valor_inicial, [1e6, 1e6, 1e6, -1e6])
    valores = np.column_stack((np.sum(flujos / (1 + tasas) ** vencimientos, axis=1),
                               efectivo / fx, unidades_apple * apple / fx, unidades_danone * danone))
    pnl = valores - valor_inicial
    fx_solo = (efectivo + unidades_apple * actual[6]) / fx - sum(valor_inicial[1:3])
    assert np.sum(flujos / (1 + actual[:5] + .0001) ** vencimientos) < valor_inicial[0]
    assert unidades_danone * (actual[7] + .01) < valor_inicial[3]
    assert (fx_solo[fx > actual[5]] < 0).all()
    escribir_csv(salida, "escenarios_historicos.csv",
                 ["fila inicial en Series", "fila final en Series", *[f"TCC {n}Y escenario" for n in vencimientos],
                  "EURUSD escenario", "Apple USD escenario", "Danone EUR escenario", *[f"P&L {a} EUR" for a in ACTIVOS],
                  "P&L con Danone EUR", "P&L sin Danone EUR", "P&L solo EURUSD EUR"],
                 zip(range(5, 493), range(6, 494), *tasas.T, fx, apple, danone, *pnl.T,
                     pnl.sum(axis=1), pnl[:, :3].sum(axis=1), fx_solo))
    return {"n_escenarios": len(pnl), "nominal_bono": nominal, "cupon_bono": .03 * nominal,
            "unidades_apple": unidades_apple, "unidades_danone": unidades_danone,
            "valor_inicial": dict(zip(ACTIVOS, valor_inicial.tolist())),
            "con_danone": resumen_historico(pnl, fx_solo), "sin_danone": resumen_historico(pnl[:, :3], fx_solo)}


def shocks(niveles):
    variaciones = np.diff(niveles, axis=0)
    variaciones[:, :2] /= niveles[:-1, :2]
    return variaciones


def put(spot, vol, plazo, strike, tasa):
    spot = np.asarray(spot, dtype=float)
    seguro = np.where(spot > 0, spot, strike)
    d1 = (np.log(seguro / strike) + (tasa + vol**2 / 2) * plazo) / (vol * np.sqrt(plazo))
    d2 = d1 - vol * np.sqrt(plazo)
    descuento = strike * np.exp(-tasa * plazo)
    return np.where(spot > 0, descuento * ndtr(-d2) - spot * ndtr(-d1), descuento)


def partes_condicionales(cov, lineal, gamma):
    var_b = cov[..., 0, 0]
    resto = lineal.copy()
    resto[0] = 0
    cov_yb = cov[..., 0, :] @ resto
    var_y = resto @ cov @ resto
    var_cond = var_y - cov_yb**2 / var_b
    assert np.all(var_cond > 0)
    return lineal[0] * np.sqrt(var_b) + cov_yb / np.sqrt(var_b), gamma * var_b, np.sqrt(var_cond)


def var_exacto(cov, lineal, gamma, tiempo):
    a, g, residuo = partes_condicionales(cov, lineal, gamma)

    def cdf(x):
        return quad(lambda z: ndtr((x - tiempo - a*z - g*z*z)/residuo)
                    * np.exp(-z*z/2) / np.sqrt(2*np.pi), -10, 10, epsabs=1e-11)[0]

    amplitud = 20 * (abs(a) + abs(g) + residuo)
    raiz = brentq(lambda x: cdf(x) - .01, tiempo - amplitud, tiempo + amplitud, xtol=1e-7)
    assert abs(cdf(raiz) - .01) < 1e-9
    return -raiz


def var_ventanas(cov, lineal, gamma, tiempo, n_nodos):
    a, g, residuo = partes_condicionales(cov, lineal, gamma)
    z, pesos = roots_hermitenorm(n_nodos)
    pesos /= np.sqrt(2 * np.pi)
    centro = tiempo + a[:, None]*z + g[:, None]*z**2
    amplitud = 20*(abs(a) + abs(g) + residuo)
    bajo, alto = tiempo - amplitud, tiempo + amplitud
    for _ in range(38):
        medio = (bajo + alto) / 2
        inferior = ndtr((medio[:, None] - centro) / residuo[:, None]) @ pesos < .01
        bajo = np.where(inferior, medio, bajo)
        alto = np.where(inferior, alto, medio)
    return -(bajo + alto) / 2


def cov_ventanas(variaciones):
    ventanas = np.lib.stride_tricks.sliding_window_view(variaciones, 251, axis=0)
    centradas = ventanas - ventanas.mean(axis=-1, keepdims=True)
    return (10/250) * (centradas @ centradas.swapaxes(-1, -2))


def rango_ventanas(cov, lineal, gamma, tiempo):
    aproximado = var_ventanas(cov, lineal, gamma, tiempo, 96)
    valores = var_ventanas(cov, lineal, gamma, tiempo, 192)
    diferencia = np.abs(aproximado - valores)
    error = float(diferencia.max())
    orden = np.argsort(-valores, kind="stable")
    # Chequear exactamente los candidatos cercanos al máximo y los primeros diez.
    candidatos = np.unique(np.r_[orden[:10], np.flatnonzero(valores >= valores[orden[0]] - max(1, 2*error)),
                                 np.flatnonzero(diferencia > .02)])
    exactos = np.array([var_exacto(cov[i], lineal, gamma, tiempo) for i in candidatos])
    error_exacto = float(np.max(np.abs(exactos - valores[candidatos])))
    valores[candidatos] = exactos
    orden = np.argsort(-valores, kind="stable")
    assert np.all(np.isin(orden[:2], candidatos))
    ranking = np.empty(len(orden), dtype=int)
    ranking[orden] = np.arange(1, len(orden)+1)
    return valores, ranking, int(orden[0]), {"error_96_192_eur": error,
            "error_candidatos_eur": error_exacto, "ventanas_con_cuadratura_adaptativa": len(candidatos),
            "margen_segunda_eur": float(valores[orden[0]] - valores[orden[1]])}


def caso2(salida, n_principal, fuente=ORIGINALES / "MEFC Datos ejercicios riesgo mercado 2026.xlsx"):
    wb = libro(fuente)
    datos = list(wb["Datos_ejercicio"].iter_rows(min_row=4, max_row=4697, min_col=2, max_col=5, values_only=True))[::-1]
    wb.close()
    fechas = [r[0].date().isoformat() for r in datos]
    niveles = np.array([r[1:] for r in datos])
    assert fechas == sorted(set(fechas)) and len(fechas) == 4694
    assert fechas[-504] == "2024-05-24" and fechas[-1] == "2026-05-15"
    assert np.isfinite(niveles).all() and (niveles > 0).all()
    b0, tef0, sigma0 = niveles[-1]
    n_b, n_tef, n_put = 30_000, 50_000, 30_000
    tasa, t0, t1 = .03, .5, .5 - 10/365
    p0 = float(put(b0, sigma0, t0, b0, tasa))
    tiempo = float(n_put * (put(b0, sigma0, t1, b0, tasa) - p0))
    d1 = (tasa + sigma0**2/2)*np.sqrt(t0)/sigma0
    delta = norm.cdf(d1)-1
    gamma = norm.pdf(d1)/(b0*sigma0*np.sqrt(t0))
    vega = b0*norm.pdf(d1)*np.sqrt(t0)
    ds, dv = .001, .00001
    arriba, abajo = [float(put(b0+d, sigma0, t0, b0, tasa)) for d in (ds, -ds)]
    finita = np.array([(arriba-abajo)/(2*ds), (arriba-2*p0+abajo)/ds**2,
                      (put(b0, sigma0+dv, t0, b0, tasa)-put(b0, sigma0-dv, t0, b0, tasa))/(2*dv)])
    np.testing.assert_allclose(finita, [delta, gamma, vega], rtol=1e-5)
    assert 0 < p0 < b0*np.exp(-tasa*t0) and delta < 0 < gamma and vega > 0
    iniciales = np.array([b0*n_b, tef0*n_tef, p0*n_put])
    v0 = float(iniciales.sum())
    lineal = np.array([b0*(n_b+n_put*delta), tef0*n_tef, n_put*vega])
    cuadratico = .5*n_put*gamma*b0**2
    cambios = shocks(niveles)
    muestra = cambios[-503:]
    cov1 = np.cov(muestra, rowvar=False, ddof=1)
    cov10 = 10*cov1
    escala = np.sqrt(np.diag(cov10))
    rho = cov10 / np.outer(escala, escala)
    rho90 = rho.copy()
    rho90[0, 1] = rho90[1, 0] = .90
    np.testing.assert_allclose(np.diag(rho90), 1)
    np.testing.assert_allclose(rho90, rho90.T)
    eig = np.linalg.eigvalsh(rho90)
    assert eig[0] > 0
    cov90 = rho90 * np.outer(escala, escala)
    np.testing.assert_allclose(np.diag(cov90), np.diag(cov10), rtol=1e-13)
    var_dgv = var_exacto(cov10, lineal, cuadratico, tiempo)
    var_lineal = float(-tiempo - norm.ppf(.01)*np.sqrt(lineal @ cov10 @ lineal))
    error_lineal = var_exacto(cov10, lineal, 0, tiempo) - var_lineal
    assert abs(error_lineal) < 1e-5
    muestras = sorted({*MUESTRAS, n_principal})
    normales = np.random.default_rng(SEMILLA).standard_normal((n_principal, 3))

    def valorar(x):
        b, tef, vol = (b0*(1+x[:, 0]), tef0*(1+x[:, 1]), sigma0+x[:, 2])
        n_vol = int((vol <= 0).sum())
        n_spot = int(((b <= 0) | (tef <= 0)).sum())
        b, tef, vol = np.maximum(b, 0), np.maximum(tef, 0), np.where(vol > 0, vol, .0001)
        pnl = np.column_stack((n_b*b, n_tef*tef, n_put*put(b, vol, t1, b0, tasa))) - iniciales
        return pnl, n_vol, n_spot

    mc = {}
    for nombre, cov in (("base", cov10), ("rho_090", cov90)):
        x = normales @ np.linalg.cholesky(cov).T
        promedio = x.mean(axis=0)
        observada = np.cov(x, rowvar=False)
        z_media = promedio/(escala/np.sqrt(len(x)))
        error_cov = np.max(np.abs((observada - cov)/np.outer(escala, escala)))
        assert np.max(np.abs(z_media)) < 5 and error_cov < .012
        pnl, n_vol, n_spot = valorar(x)
        total = pnl.sum(axis=1)
        vars = {f"var_{n}": -cuantil(total[:n], .01) for n in muestras}
        mc[nombre] = {**vars, "var_principal": vars[f"var_{n_principal}"],
                      "cambio_muestra_eur": vars["var_400000"]-vars["var_200000"], "media_simulada": promedio.tolist(),
                      "max_error_cov_estandarizada": float(error_cov), "z_media": z_media.tolist(),
                      "cov_simulada": observada.tolist(), "vol_no_positivas": n_vol, "spots_no_positivos": n_spot}
        if nombre == "base":
            polinomio = tiempo + x @ lineal + cuadratico*x[:, 0]**2
            probabilidad = float(np.mean(polinomio <= -var_dgv))
            assert abs(probabilidad - .01) < 4*np.sqrt(.01*.99/len(x))
            var_pol = -cuantil(polinomio, .01)

    punto = fechas.index("2022-09-09")
    np.testing.assert_allclose(niveles[punto-1:punto+2, 2], [.34987, .10464, .33416])
    variante = niveles.copy()
    variante[punto, 2] = niveles[[punto-1, punto+1], 2].mean()
    cov252 = cov_ventanas(cambios)
    assert len(cov252) == 4443
    var252, rank252, mejor, control252 = rango_ventanas(cov252, lineal, cuadratico, tiempo)
    acciones = np.array([b0*n_b, tef0*n_tef, 0])
    var_acciones = -norm.ppf(.01)*np.sqrt(acciones @ cov252 @ acciones)
    orden_acciones = np.argsort(-var_acciones, kind="stable")
    rank_acciones = np.empty(len(orden_acciones), dtype=int)
    rank_acciones[orden_acciones] = np.arange(1, len(orden_acciones)+1)
    var_sens, rank_sens, mejor_sens, control_sens = rango_ventanas(
        cov_ventanas(shocks(variante)), lineal, cuadratico, tiempo)
    escribir_csv(salida, "ventanas_estres.csv",
                 ["inicio", "fin", "VaR con put EUR", "puesto con put", "VaR solo acciones EUR",
                  "puesto solo acciones", "VaR sensibilidad volatilidad EUR", "puesto sensibilidad"],
                 zip(fechas, fechas[251:], var252, rank252, var_acciones, rank_acciones, var_sens, rank_sens))
    escribir_csv(salida, "calibracion_reciente.csv", ["fecha inicial", "fecha final", *FACTORES],
                 zip(fechas[-504:-1], fechas[-503:], *muestra.T))
    pnl_adverso, _, _ = valorar(np.array([[-.18, -.12, .10]]))
    def ventana(i, valores):
        return {"inicio": fechas[i], "fin": fechas[i+251], "var": float(valores[i])}

    return {"fecha": fechas[-1], "inicio_reciente": fechas[-504], "n_cambios": len(muestra),
            "orden_factores": FACTORES, "valor_inicial": dict(zip(["BBVA", "Telefónica", "Put BBVA"], iniciales.tolist())),
            "v0": v0, "spot_bbva": b0, "spot_telefonica": tef0, "vol_inicial": sigma0, "t0": t0, "t1": t1,
            "put_unitaria": p0, "delta": delta, "gamma": gamma, "vega": vega, "griegas_finitas": finita.tolist(),
            "tiempo_eur": tiempo, "lineal": lineal.tolist(), "cuadratico": cuadratico,
            "var_dgv": var_dgv, "var_primer_orden": var_lineal, "impacto_primer_orden": var_lineal-var_dgv,
            "error_control_normal": error_lineal, "var_simulacion_polinomio": var_pol, "cola_en_cuantil_dgv": probabilidad,
            "cov_dia": cov1.tolist(), "cov_10": cov10.tolist(), "cov_10_rho_090": cov90.tolist(),
            "correlacion": rho.tolist(), "correlacion_090": rho90.tolist(), "autovalores_090": eig.tolist(),
            "n_principal_mc": n_principal, "mc": mc,
            "estres": ventana(mejor, var252), "estres_solo_acciones": ventana(int(orden_acciones[0]), var_acciones),
            "rango_solo_acciones_en_ventana_ganadora": int(rank_acciones[mejor]),
            "var_solo_acciones_en_ventana_ganadora": float(var_acciones[mejor]),
            "estres_vol_imputada": ventana(mejor_sens, var_sens), "vol_imputada": variante[punto, 2],
            "ventanas": len(cov252), "controles_ventanas": control252, "controles_ventanas_sensibilidad": control_sens,
            "pnl_adverso": dict(zip(["BBVA", "Telefónica", "Put BBVA"], pnl_adverso[0].tolist())),
            "pnl_adverso_total": float(pnl_adverso.sum()), "limite": LIMITE,
            "holgura_limite": LIMITE - mc["base"]["var_principal"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True, help="Carpeta donde escribir el soporte de la ejecución")
    parser.add_argument("--escenarios", type=int, default=2_000_000, help="Tamaño principal de Monte Carlo")
    parser.add_argument("--desde-repo", action="store_true", help="Usar las series conservadas en la edición v1-05")
    args = parser.parse_args()
    if args.escenarios < MUESTRAS[-1]:
        parser.error("El tamaño principal debe conservar al menos los 400.000 escenarios de control.")
    carpeta, esperadas = (COPIAS, HUELLAS_COPIAS) if args.desde_repo else (ORIGINALES, FUENTES)
    huellas = {nombre: sha256((carpeta/nombre).read_bytes()).hexdigest() for nombre in esperadas}
    fuente1, fuente2 = (carpeta/n for n in esperadas if n.endswith(".xlsx"))
    if huellas != esperadas:
        raise ValueError("Las huellas de las fuentes no coinciden con el plan v1.")
    if args.salida.exists():
        parser.error("Usa una ruta nueva para conservar los resultados de la ejecución anterior.")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    provisional = args.salida.with_name(f".{args.salida.name}-{uuid4().hex}.tmp")
    provisional.mkdir()
    try:
        with catch_warnings():
            filterwarnings("ignore", message="Unknown extension is not supported and will be removed")
            resultados = {"plan": "v1", "commit_plan": "468408e", "fuentes_sha256": huellas,
                          "numpy": np.__version__, "scipy": scipy.__version__, "semilla": SEMILLA,
                          "caso1": caso1(provisional, fuente1), "caso2": caso2(provisional, args.escenarios, fuente2)}
            if args.desde_repo:
                resultados["origen"] = "edicion-v1-05"
        (provisional / "resultados.json").write_text(
            json.dumps(resultados, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        provisional.rename(args.salida.resolve())
    finally:
        if provisional.exists():
            for archivo in provisional.iterdir():
                archivo.unlink()
            provisional.rmdir()
    print(args.salida / "resultados.json")


if __name__ == "__main__":
    main()
