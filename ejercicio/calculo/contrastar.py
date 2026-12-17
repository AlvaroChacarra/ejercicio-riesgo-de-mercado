"""Contraste numérico sin leer las respuestas al calcular. Exporta los puntos de control para Excel."""
import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path
from warnings import catch_warnings, filterwarnings

import numpy as np
import scipy
from openpyxl import load_workbook
from scipy.optimize import brentq
from scipy.special import ndtr, roots_hermitenorm
from scipy.stats import binom, norm

from auditar import auditar_historico, auditar_opciones
from resolver import caso1, caso2, escribir_csv, SEMILLA, COPIAS, HUELLAS_COPIAS

N = 2_000_000


def datos(archivo):
    with catch_warnings():
        filterwarnings("ignore", message="Unknown extension is not supported.*")
        return load_workbook(archivo, data_only=True, keep_links=False, read_only=True)


def tabla(hoja, inicio, fin, izq, der):
    return list(hoja.iter_rows(min_row=inicio, max_row=fin, min_col=izq, max_col=der, values_only=True))


def historico(libro, referencia):
    """Otra construcción del P&G. Se usan ratios de descuentos y rentabilidades en EUR."""
    w = datos(libro)
    h = np.array(tabla(w["Series"], 5, 493, 1, 9))
    np.testing.assert_array_equal(h[:, 0], np.arange(1, 490))
    assert np.isfinite(h).all() and (h[:, 6:] > 0).all()
    y = np.array(tabla(w["Series"], 2, 2, 2, 6)[0])
    w.close()
    k = np.arange(1, 6)
    pagos = np.array([3, 3, 3, 3, 103])
    pv = pagos / (1 + y)**k
    dy = np.diff(h[:, 1:6], axis=0) / 100
    bono = (((1 + y) / (1 + y + dy))**k - 1) @ (pv / sum(pv))
    fx, a, d = (h[1:, 6:] / h[:-1, 6:]).T
    pnl = 1e6 * np.column_stack((bono, 1/fx - 1, a/fx - 1, 1 - d))
    with (referencia/"escenarios_historicos.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, delimiter=";"))[1:]
    esperado = np.array([x[10:14] for x in rows], float)
    error = float(abs(esperado - pnl).max())
    assert error < 1e-6
    orden = np.argsort(pnl.sum(axis=1))
    bordes = orden[23:25]
    perdidas = -pnl[bordes].sum(axis=1)
    # Eliminar cada posición y volver a ordenar la cartera restante.
    sin = pnl.sum(axis=1, keepdims=True) - pnl
    var_sin = -np.quantile(sin, .05, axis=0, method="weibull")
    incremental = float(perdidas @ [.55, .45]) - var_sin
    # El histórico se expresa en puntos porcentuales y la curva inicial en decimal.
    relativo = y[0] * (h[1:, 1] / h[:-1, 1] - 1)
    tipos = {}
    for metodo, cambios in (("absoluto", dy[:, 0]), ("relativo", relativo)):
        j = int(cambios.argmax())
        tipos[metodo] = dict(max_pb=float(cambios[j]*1e4), fila=j+5,
                             desde_pct=float(h[j, 1]), hasta_pct=float(h[j+1, 1]))
    return dict(var_sin=var_sin.tolist(), incremental=incremental.tolist(), tipos_1a=tipos,
                error_max_pyg_eur=error, filas_series=[[int(i+5), int(i+6)] for i in bordes],
                perdidas=perdidas.tolist(), var=float(perdidas @ [.55, .45]),
                es=float(-pnl[orden[:24]].sum()/24))


def valoracion_integrada(cov, c, nodos):
    """Condiciona en BBVA y vol. Integra Telefónica, lineal, por su CDF condicional."""
    # Reordenar la matriz cambia el condicionamiento, no la distribución conjunta.
    L = np.linalg.cholesky(cov[np.ix_([0, 2, 1], [0, 2, 1])])
    z, w = roots_hermitenorm(nodos)
    w /= np.sqrt(2*np.pi)
    u, v = np.meshgrid(z, z)
    k, t = c["spot_bbva"], c["t1"]
    b = np.maximum(0, k*(1 + L[0, 0]*u))
    vol = c["vol_inicial"] + L[1, 0]*u + L[1, 1]*v
    vol = np.where(vol > 0, vol, .0001)
    d1 = (np.log(np.where(b > 0, b/k, 1)) + (.03 + vol**2/2)*t)/(vol*np.sqrt(t))
    d2 = d1 - vol*np.sqrt(t)
    # Paridad put-call. S + put = call + strike descontado.
    protegido = np.where(b > 0, b*ndtr(d1) + k*np.exp(-.03*t)*ndtr(-d2), k*np.exp(-.03*t))
    tef = c["valor_inicial"]["Telefónica"]
    media_tef = tef*(1 + L[2, 0]*u + L[2, 1]*v)
    umbral = c["v0"] - 30_000*protegido
    def cola(perdida):
        resto = umbral - perdida
        f = np.where(resto >= 0, ndtr((resto - media_tef)/(tef*L[2, 2])), 0)
        return w @ f @ w - .01
    return brentq(cola, 0, 300_000)


def ventanas(datos_xls, c, referencia):
    """Comprueba simultáneamente las 4.443 raíces con una malla uniforme en [-9,9]."""
    fechas = [r[0].date().isoformat() for r in datos_xls]
    niveles = np.array([r[1:] for r in datos_xls])
    cambios = np.column_stack((niveles[1:, :2]/niveles[:-1, :2]-1, np.diff(niveles[:, 2])))
    # Calibración independiente con np.cov por cada intervalo.
    matrices = np.array([np.cov(cambios[j:j+251].T)*10 for j in range(len(fechas)-251)])
    with (referencia/"ventanas_estres.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, delimiter=";"))[1:]
    assert len(rows) == len(matrices) == 4443
    assert all(r[:2] == [fechas[i], fechas[i+251]] for i, r in enumerate(rows))
    objetivo = np.array([float(r[2]) for r in rows])
    z = np.arange(-9, 9.01, .125)
    peso = np.exp(-z*z/2)*.125/np.sqrt(2*np.pi)
    d = np.asarray(c["lineal"])
    alfa = (matrices[:, 0] @ d)/np.sqrt(matrices[:, 0, 0])
    sd = np.sqrt(d @ matrices @ d - alfa**2)
    beta = c["cuadratico"]*matrices[:, 0, 0]
    m = c["tiempo_eur"] + np.outer(alfa, z) + np.outer(beta, z*z)
    def prob(v):
        return ndtr((-v[:, None]-m)/sd[:, None]) @ peso
    # Si ambas probabilidades encierran el 1 %, el error de cada VaR es < 0,001 EUR.
    assert (prob(objetivo-.001) > .01).all() and (prob(objetivo+.001) < .01).all()
    orden = np.argsort(-objetivo, kind="stable")
    assert [int(rows[i][3]) for i in orden] == list(range(1, len(rows)+1))
    assert (objetivo[orden[0]]-objetivo[orden[1]]) > .002
    return matrices[orden[0]], dict(n=len(rows), indice_base_1=int(orden[0])+1, segunda=rows[orden[1]][:2],
                                     max_residuo_cdf=float(abs(prob(objetivo)-.01).max()),
                                     cota_error_eur=.001)


def sorteos(c, cov_estres, salida):
    """Guardar normales independientes e identificadores, nunca P&G para pegar en Excel."""
    z = np.random.default_rng(SEMILLA).standard_normal((N, 3))
    k, t = c["spot_bbva"], c["t1"]
    out, filas = {}, []
    for nombre, cov in [("Base", c["cov_10"]), ("Rho", c["cov_10_rho_090"]), ("Estres", cov_estres)]:
        cov = np.asarray(cov)
        b, f, v = np.linalg.cholesky(cov) @ z.T
        s, vol = k*(1+b), c["vol_inicial"]+v
        assert min(s.min(), vol.min(), (1+f).min()) > 0
        d1 = (np.log(s/k)+(.03 + vol**2/2)*t)/(vol*np.sqrt(t))
        d2 = d1 - vol*np.sqrt(t)
        protegido = s*ndtr(d1)+k*np.exp(-.03*t)*ndtr(-d2)
        pyg = 30_000*protegido + c["valor_inicial"]["Telefónica"]*(1+f) - c["v0"]
        orden = np.argsort(pyg, kind="stable")
        j = N//100
        lo, hi = binom.ppf([.025,.975], N, .01).astype(int)
        rangos = [lo, j, j+1, hi+1]
        for r in rangos:
            i = orden[r-1]
            filas.append([nombre, N, r, int(i)+1, *z[i]])
        var = -(.99*pyg[orden[j-1]]+.01*pyg[orden[j]])
        ic = [-pyg[orden[hi]], -pyg[orden[lo-1]]]
        alt = [valoracion_integrada(cov, c, n) for n in (80, 128)]
        assert abs(alt[0]-alt[1]) < .001 and ic[0] < alt[-1] < ic[1]
        out[nombre] = dict(mc=float(var), ic95=ic, integrado=alt[-1],
                           perdidas_corte=(-pyg[orden[j-1:j+1]]).tolist(), ids=(orden[j-1:j+1]+1).tolist(),
                           error_nodos=abs(alt[-1]-alt[0]))
        if nombre != "Estres":
            np.testing.assert_allclose(var, c["mc"]["base" if nombre=="Base" else "rho_090"]["var_principal"],
                                       atol=1e-6, rtol=0)
        if nombre == "Base":
            for n in (200_000, 400_000):
                idx = np.argsort(pyg[:n], kind="stable")
                for r in (n//100, n//100+1):
                    i = idx[r-1]
                    filas.append([nombre, n, r, int(i)+1, *z[i]])
    escribir_csv(salida, "sorteos.csv", ["modelo","n","rango","id","z1","z2","z3"], filas)
    return out


def cornish_fisher(cov, b, dgv):
    """Control del cuantil DGV con la corrección por asimetría de Cornish-Fisher."""
    lineal = np.asarray(b["lineal"])
    g = b["cuadratico"]
    # P&G = c + L + g X², con X el rendimiento de BBVA y L normal centrada.
    vx, vl, cov_lx = cov[0, 0], lineal @ cov @ lineal, cov[0] @ lineal
    media = b["tiempo_eur"] + g*vx
    sd = np.sqrt(vl + 2*(g*vx)**2)
    asimetria = (6*g*cov_lx**2 + 8*(g*vx)**3) / sd**3
    z = norm.ppf(.01)
    z_cf = z + (z**2-1)*asimetria/6
    var = -media - sd*z_cf
    return dict(media=media, desviacion=sd, asimetria=asimetria, z_cf=z_cf, var=var,
                diferencia=var-dgv, impacto=-b["tiempo_eur"]-z*np.sqrt(vl)-var)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--libros", type=Path, default=COPIAS)
    parser.add_argument("--salida", required=True, type=Path, help="Carpeta nueva, sin sobrescribir ejecuciones")
    args = parser.parse_args()
    libros = [args.libros/nombre for nombre in HUELLAS_COPIAS]
    if not all(p.is_file() for p in libros):
        parser.error("Deben estar los dos libros con los nombres de entrega en --libros.")
    out = args.salida
    out.mkdir(exist_ok=False, parents=True)
    a, b = caso1(out, libros[0]), caso2(out, N, libros[1])
    bruto = {"caso1": a, "caso2": b, "semilla": SEMILLA, "libros": [p.name for p in libros],
             "fuentes_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in libros},
             "numpy": np.__version__, "scipy": scipy.__version__}
    (out/"recalculo.json").write_text(json.dumps(bruto, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    h = historico(libros[0], out)
    for nombre in ("var", "es"):
        validar = a["con_danone"][nombre]
        np.testing.assert_allclose(h[nombre], validar, rtol=0, atol=1e-6)
    w = datos(libros[1])
    filas = tabla(w["Datos_ejercicio"], 4, 4697, 2, 5)[::-1]
    w.close()
    cov, ctrl = ventanas(filas, b, out)
    cf = {"reciente": cornish_fisher(np.asarray(b["cov_10"]), b, b["var_dgv"]),
          "estres": cornish_fisher(cov, b, b["estres"]["var"])}
    np.testing.assert_allclose(h["var_sin"][3], a["sin_danone"]["var"], rtol=0, atol=1e-6)
    res = dict(historico=h, ventanas=ctrl, revaloracion=sorteos(b, cov, out), cornish_fisher=cf)
    (out/"contraste.json").write_text(json.dumps(res, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    auditoria = {"caso1": auditar_historico(out, a, libros[0]),
                 "caso2": auditar_opciones(out, b, SEMILLA, libros[1])}
    (out/"auditoria.json").write_text(json.dumps(auditoria, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(out/"contraste.json")


if __name__ == "__main__":
    main()
