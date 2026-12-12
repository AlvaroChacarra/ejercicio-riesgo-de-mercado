"""Comprobaciones independientes y sensibilidades de la segunda acometida."""

import argparse
import csv
import json
from pathlib import Path
from warnings import catch_warnings, filterwarnings

import numpy as np
from openpyxl import load_workbook
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import binom, norm


def percentil_excel(muestra, p):
    datos = sorted(muestra)
    posicion = (len(datos) + 1) * p - 1
    indice = int(posicion)
    return datos[indice] + (posicion - indice) * (datos[indice + 1] - datos[indice])


def leer_csv(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def auditar_historico(ruta, base, original):
    filas = leer_csv(ruta / "escenarios_historicos.csv")
    activos = ["Bono", "Efectivo USD", "Apple", "Danone"]
    columnas = [f"P&L {a} EUR" for a in activos]
    pnl = np.array([[float(fila[c]) for c in columnas] for fila in filas])
    escenarios = np.array([float(fila["P&L con Danone EUR"]) for fila in filas])
    fx = np.array([float(fila["P&L solo EURUSD EUR"]) for fila in filas])
    np.testing.assert_allclose(pnl.sum(axis=1), escenarios, atol=1e-8, rtol=0)
    valores = {}
    for nombre, muestra in (("con_danone", escenarios), ("sin_danone", pnl[:, :3].sum(axis=1))):
        resultado = base[nombre]
        q = percentil_excel(muestra, .05)
        medidas = [-q, -percentil_excel(fx, .05), percentil_excel(muestra, .95), -muestra[muestra < q].mean()]
        np.testing.assert_allclose(medidas, [resultado[k] for k in ("var", "var_fx", "ear", "es")], atol=1e-8, rtol=0)
        valores[nombre] = {"var_exc": -q, "var_inc_sensibilidad": float(-np.percentile(muestra, 5))}
    # Cambia solo el nominal: P&L del bono proporcional al nominal fijo.
    con_nominal_millon = escenarios + pnl[:, 0] * (1e6 / base["nominal_bono"] - 1)
    wb = load_workbook(original, read_only=True, data_only=True, keep_links=False)
    serie = wb["Series"]
    hoy = np.array(next(serie.iter_rows(min_row=2, max_row=2, min_col=2, max_col=9, values_only=True)))
    datos = np.array(list(serie.iter_rows(min_row=5, max_row=493, min_col=2, max_col=9, values_only=True)))
    wb.close()
    tasas = hoy[:5] + (datos[10:, :5] - datos[:-10, :5])/100
    fx10, apple, danone = (hoy[5:] * datos[10:, 5:]/datos[:-10, 5:]).T
    flujos = base["nominal_bono"]*np.array([.03, .03, .03, .03, 1.03])
    total10 = (np.sum(flujos/(1+tasas)**np.arange(1, 6), axis=1)
               + (1_078_300 + base["unidades_apple"]*apple)/fx10
               + base["unidades_danone"]*danone - sum(base["valor_inicial"].values()))
    return {"escenarios_verificados": len(filas), "percentiles_recalculados": valores,
            "var_si_nominal_1m": -percentil_excel(con_nominal_millon, .05),
            "sensibilidad_diez_intervalos": {"n": len(total10), "var": -percentil_excel(total10, .05)}}


def var_condicionando_en_componente_lineal(cov, coeficientes, gamma, tiempo):
    """Integra sobre Y y usa las dos raíces de la desigualdad cuadrática en BBVA."""
    resto = coeficientes.copy()
    resto[0] = 0
    sd_y = np.sqrt(resto @ cov @ resto)
    cov_by = cov[0, :] @ resto
    sd_b = np.sqrt(cov[0, 0] - (cov_by / sd_y)**2)
    a = coeficientes[0]

    def cdf(x):
        borde = min(10, (x - tiempo + a*a/(4*gamma))/sd_y)
        if borde <= -10:
            return 0

        def integrando(z):
            discr = max(0, a*a + 4*gamma*(x - tiempo - sd_y*z))
            bajo = (-a - np.sqrt(discr))/(2*gamma)
            alto = (-a + np.sqrt(discr))/(2*gamma)
            media = cov_by/sd_y*z
            return (norm.cdf((alto-media)/sd_b) - norm.cdf((bajo-media)/sd_b))*norm.pdf(z)

        return quad(integrando, -10, borde, epsabs=1e-10)[0]

    return -brentq(lambda x: cdf(x) - .01, -1e6, 1e6, xtol=1e-6)


def auditar_opciones(ruta, caso, seed, ruta_excel):
    filas = leer_csv(ruta / "calibracion_reciente.csv")
    muestra = np.array([[float(r[c]) for c in caso["orden_factores"]] for r in filas])
    comprobada = 10 * np.cov(muestra.T, ddof=1)
    np.testing.assert_allclose(comprobada, caso["cov_10"], atol=1e-12, rtol=0)
    t0, t1, strike = caso["t0"], caso["t1"], caso["spot_bbva"]
    sigma = caso["vol_inicial"]
    tasa = .03

    def precio(bs, vs, plazo):
        x = (np.log(bs/strike) + (tasa + vs*vs/2)*plazo)/(vs*np.sqrt(plazo))
        return strike*np.exp(-tasa*plazo)*norm.cdf(vs*np.sqrt(plazo)-x) - bs*norm.cdf(-x)

    p0 = precio(strike, sigma, t0)
    v0 = 30_000 * (strike + p0) + 50_000 * caso["spot_telefonica"]
    np.testing.assert_allclose(v0, caso["v0"], rtol=0, atol=1e-8)
    coef = np.array(caso["lineal"])
    var_alterno = var_condicionando_en_componente_lineal(comprobada, coef, caso["cuadratico"], caso["tiempo_eur"])
    np.testing.assert_allclose(var_alterno, caso["var_dgv"], atol=1e-4, rtol=0)
    z = np.random.default_rng(seed).standard_normal((2_000_000, 3))

    def pnl_simulado(cov, con_put=True):
        a = z @ np.linalg.cholesky(cov).T
        b, t = strike*(1+a[:, 0]), caso["spot_telefonica"]*(1+a[:, 1])
        v = sigma+a[:, 2]
        assert np.all((b > 0) & (t > 0) & (v > 0))
        total = 30_000*(b-strike) + 50_000*(t-caso["spot_telefonica"])
        if con_put:
            total += 30_000*(precio(b, v, t1)-p0)
        return total

    def cuantificar(muestra_mc):
        orden = np.sort(muestra_mc)
        inferior, superior = binom.ppf([.025, .975], len(orden), .01).astype(int)
        return {"var": float(-np.quantile(orden, .01, method="weibull")),
                "intervalo_mc_95": [-orden[superior], -orden[inferior-1]]}

    control_mc = {}
    for nombre, cov in (("base", comprobada), ("rho_090", np.array(caso["cov_10_rho_090"]))):
        total = pnl_simulado(cov)
        parcial, principal = cuantificar(total[:400_000]), cuantificar(total)
        np.testing.assert_allclose(parcial["var"], caso["mc"][nombre]["var_400000"], atol=1e-7, rtol=0)
        extensivo = caso["mc"][nombre].get("var_2000000")
        if extensivo is not None:
            np.testing.assert_allclose(principal["var"], extensivo, atol=1e-7, rtol=0)
        control_mc[nombre] = {**parcial, "var_2_millones": principal["var"],
                              "intervalo_2_millones_95": principal["intervalo_mc_95"]}
    bbva, tef = .82*strike, .88*caso["spot_telefonica"]
    pnl_adverso = 30_000*(bbva+precio(bbva, sigma+.10, t1)) + 50_000*tef - v0
    np.testing.assert_allclose(pnl_adverso, caso["pnl_adverso_total"], atol=1e-7, rtol=0)
    # Sensibilidad de horizonte: seis incrementos diarios y la misma reducción natural del plazo.
    var_dgv_seis = var_condicionando_en_componente_lineal(
        comprobada * .6, coef, caso["cuadratico"], caso["tiempo_eur"])
    paso_un_dia = 30_000*(precio(strike, sigma, t0-1/365) - p0)
    var_dgv_un_dia = var_condicionando_en_componente_lineal(
        comprobada/10, coef, caso["cuadratico"], paso_un_dia)
    adverso_vol = {}
    for salto in (0, -.10):
        pnl = 30_000*(bbva+precio(bbva, sigma+salto, t1)) + 50_000*tef - v0
        adverso_vol[str(salto)] = float(pnl)
    ventanas = leer_csv(ruta / "ventanas_estres.csv")
    cambios_imputacion = np.array([float(r["VaR sensibilidad volatilidad EUR"]) - float(r["VaR con put EUR"])
                                  for r in ventanas])
    with catch_warnings():
        filterwarnings("ignore", message="Unknown extension is not supported and will be removed")
        wb = load_workbook(ruta_excel, read_only=True, data_only=True)
        estres = caso["estres"]
        niveles = np.array([fila[1:] for fila in wb["Datos_ejercicio"].iter_rows(
            min_row=4, max_row=4697, min_col=2, max_col=5, values_only=True)
            if estres["inicio"] <= fila[0].date().isoformat() <= estres["fin"]][::-1])
        wb.close()
    assert niveles.shape == (252, 3)
    cambios = np.diff(niveles, axis=0)
    cambios[:, :2] /= niveles[:-1, :2]
    cov_estres = 10*np.cov(cambios.T)
    contrastes = {
        "mercado_seis_sesiones": cuantificar(pnl_simulado(comprobada * .6)),
        "mercado_reciente_sin_put": cuantificar(pnl_simulado(comprobada, con_put=False)),
        "ventana_estres_revaloracion_completa": cuantificar(pnl_simulado(cov_estres)),
    }
    return {"var_dgv_condicionando_en_y": var_alterno, "monte_carlo": control_mc,
            "pnl_adverso_independiente": pnl_adverso, "sensibilidad_dgv_seis_incrementos": var_dgv_seis,
            "sensibilidad_raiz_del_tiempo": {"dgv_un_dia": var_dgv_un_dia,
                                            "un_dia_por_raiz_de_diez": var_dgv_un_dia*np.sqrt(10)},
            "pnl_adverso_alternativas_volatilidad": adverso_vol,
            "contrastes_mc_2_millones": contrastes,
            "delta_neto_acciones_bbva": 30_000 * (1 + caso["delta"]),
            "vega_eur_por_punto": 30_000*caso["vega"]/100,
            "ventanas_con_cambio_vol_mayor_1cent": int((abs(cambios_imputacion) > .01).sum()),
            "max_cambio_imputacion_eur": float(np.max(abs(cambios_imputacion)))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ejecucion", type=Path, required=True)
    ruta = parser.parse_args().ejecucion
    datos = json.loads((ruta/"resultados.json").read_text(encoding="utf8"))
    from hashlib import sha256
    from resolver import COPIAS, FUENTES, HUELLAS_COPIAS, ORIGINALES
    carpeta, firmas = ((COPIAS, HUELLAS_COPIAS) if datos.get("origen") == "edicion-v1-03"
                       else (ORIGINALES, FUENTES))
    if datos["fuentes_sha256"] != firmas or any(
            sha256((carpeta/n).read_bytes()).hexdigest() != h for n, h in firmas.items()):
        raise ValueError("Fuentes distintas de las verificadas en la ejecución.")
    fuente1, fuente2 = (carpeta/n for n in firmas if n.endswith(".xlsx"))
    auditoria = {"caso1": auditar_historico(ruta, datos["caso1"], fuente1),
                 "caso2": auditar_opciones(ruta, datos["caso2"], datos["semilla"], fuente2)}
    (ruta/"auditoria.json").write_text(json.dumps(auditoria, ensure_ascii=False, indent=2, allow_nan=False)
                                      + "\n", encoding="utf-8")
    print(ruta/"auditoria.json")


if __name__ == "__main__":
    main()
