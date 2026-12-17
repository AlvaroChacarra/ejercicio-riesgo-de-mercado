"""Concilia los libros guardados con los resultados y los CSV producidos por contrastar.py."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
from warnings import catch_warnings, filterwarnings

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter


def leer(ruta, valores=True):
    with catch_warnings():
        filterwarnings("ignore", message="Unknown extension is not supported.*")
        return load_workbook(ruta, data_only=valores)


def validar(actual, esperado, ref, tol=1e-6):
    if isinstance(actual, datetime):
        actual = actual.date().isoformat()
    if isinstance(esperado, (int, float)):
        ok = isinstance(actual, (float, int)) and math.isclose(actual, esperado, abs_tol=tol, rel_tol=1e-13)
    else:
        ok = actual == esperado
    if not ok:
        raise ValueError(f"{ref} contiene {actual!r}, se esperaba {esperado!r}")


def verificar_csv(hoja, csvfile, filas, columnas, fechas=0):
    with csvfile.open(encoding="utf-8-sig", newline="") as src:
        lector = csv.reader(src, delimiter=";")
        next(lector)
        datos = list(lector)
    validar(len(datos), filas, hoja.title)
    for i, fila in enumerate(datos, start=9):
        for j, k in enumerate(columnas, start=2):
            valor = fila[k]
            if hoja.title == "Sorteos" and j == 2:
                valor = {"Rho": "ρ = 0,90", "Estres": "Estrés"}.get(valor, valor)
            elif j >= fechas + 2:
                valor = float(valor)
            c = hoja.cell(i, j)
            validar(c.value, valor, hoja.title+"!"+c.coordinate, 1e-12 if hoja.title in ("Cambios", "Sorteos") else 1e-6)
    return filas


def conciliar(libros, ejecucion, referencia=None):
    resultados = json.loads((ejecucion/"recalculo.json").read_text(encoding="utf-8"))
    controles = json.loads((ejecucion/"contraste.json").read_text(encoding="utf-8"))
    a, b = resultados["caso1"], resultados["caso2"]
    c = a["con_danone"]
    mc = controles["revaloracion"]
    respuestas = [
        {"B1": c["factores"], "B2": c["var"], "B3": c["var_fx"], "B4": c["ear"],
         "B5": c["ratio"], "B6": c["es"], "B7": c["mayor"], "B8": c["menor"],
         "C7": c["aportaciones"][c["mayor"]], "C8": c["aportaciones"][c["menor"]]},
        {"C5": b["var_dgv"], "C6": mc["Base"]["mc"], "C8": b["impacto_primer_orden"],
         "C11": b["estres"]["var"], "C12": b["estres"]["inicio"], "D12": b["estres"]["fin"]},
    ]
    respuestas[1].update({"D"+n: respuestas[1]["C"+n]/b["v0"] for n in ("5", "6", "8", "11")})
    informe = {}
    for i, (n, objetivo) in enumerate(zip(["Resultados", "PlantillaResultados"], respuestas), start=1):
        archivo = next(libros.glob(f"Caso {i} *.xlsx"))
        w, f = leer(archivo), leer(archivo, False)
        validar(w.active.title, n, "Hoja activa")
        if not w[n].print_area:
            raise ValueError(f"Falta el área de impresión de {n}")
        if f._external_links:
            raise ValueError("Se han detectado dependencias externas")
        if i == 2:
            for ref in ("D5", "D6", "D8", "D11", "D15", "D16", "C23"):
                if "%" not in w[n][ref].number_format:
                    raise ValueError(f"Se esperaba formato porcentual en {ref}")
            for ref in ("C12", "D12"):
                if not w[n][ref].is_date:
                    raise ValueError(f"Fecha no nativa en {ref}")
        for hoja in f:
            if hoja.title == n:
                continue
            if hoja.title not in {"Cartera", "Series", "Datos_ejercicio"}:
                validar(hoja["B3"].hyperlink.location, f"'{n}'!A1", "Retorno desde "+hoja.title)
        campos = []
        for s in f:
            for fila in s:
                for cel in fila:
                    if cel.data_type == "f":
                        campos.append((s.title, cel.coordinate))
                        if w[s.title][cel.coordinate].value is None or "#REF!" in cel.value:
                            raise ValueError(f"Fórmula sin resultado o rota en {s.title}!{cel.coordinate}")
                    if w[s.title][cel.coordinate].data_type == "e":
                        raise ValueError(f"Error en {s.title}!{cel.coordinate}")
        for cel, valor in objetivo.items():
            validar(f[n][cel].data_type, "f", n+"!"+cel)
            validar(w[n][cel].value, valor, n+"!"+cel, 1e-10 if cel in ["D5","D6","D8","D11","B5"] else 1e-6)
        ficha = dict(sha256=hashlib.sha256(archivo.read_bytes()).hexdigest(), hoja_activa=n,
                     formulas=len(campos), celdas_plantilla=sorted(objetivo), errores=0)
        if referencia:
            old = leer(referencia/archivo.name)
            validar(w.sheetnames[:len(old.sheetnames)], old.sheetnames, "Orden de hojas inicial")
            fuentes = old.sheetnames[:old.sheetnames.index(n)]
            for s in old.worksheets[:len(fuentes)]:
                validar(list(w[s.title].values), list(s.values), "Datos de "+s.title)
            for cel, valor in objetivo.items():
                validar(old[n][cel].value, valor, "Edición previa "+n+"!"+cel)
            ficha["fuentes_iguales_a_referencia"] = fuentes
            ficha["respuestas_iguales_a_referencia"] = len(objetivo)
            old.close()
        if i == 1:
            ficha["escenarios"] = verificar_csv(w["Escenarios"], ejecucion/"escenarios_historicos.csv", 488, range(17))
            extra = {"Resultados": {"B17": a["sin_danone"]["var"], "D17": c["var"]-a["sin_danone"]["var"],
                                     "B18": c["aportaciones"]["Danone"],
                                     "D18": c["aportaciones"]["Danone"]-c["var"]+a["sin_danone"]["var"],
                                     "B21": 0, "D21": "Cuadra"},
                     "Posiciones": {"F7": a["nominal_bono"], "F9": a["unidades_apple"], "F10": a["unidades_danone"]},
                     "Cuantiles": {"F24": 0, "G24": 0, "C12": c["n_cola"]}}
            h = controles["historico"]
            extra["Sensibilidad"] = {}
            for j, metodo in enumerate(("absoluto", "relativo"), 16):
                subida = h["tipos_1a"][metodo]
                extra["Sensibilidad"].update({f"C{j}": subida["max_pb"], f"D{j}": subida["fila"],
                                               f"E{j}": subida["fila"] + 1, f"F{j}": subida["desde_pct"]/100,
                                               f"G{j}": subida["hasta_pct"]/100})
            for j, nombre in enumerate(["Bono", "Efectivo USD", "Apple", "Danone"], 19):
                extra["Sensibilidad"].update({f"D{j-12}": c["aportaciones"][nombre],
                                               f"E{j-12}": h["var_sin"][j-19],
                                               f"F{j-12}": h["incremental"][j-19]})
                extra["Cuantiles"][f"C{j}"] = c["var_individual"][nombre]
                extra["Cuantiles"][f"F{j}"] = c["aportaciones"][nombre]
        else:
            ficha["cambios"] = verificar_csv(w["Cambios"], ejecucion/"calibracion_reciente.csv", 503, range(5), 2)
            ficha["ventanas"] = verificar_csv(w["Ventanas"], ejecucion/"ventanas_estres.csv", 4443, [0,1,2,4,6], 2)
            ficha["sorteos"] = verificar_csv(w["Sorteos"], ejecucion/"sorteos.csv", 16, range(7))
            for fila, modelo in [(10,"Base"), (18,"Rho"), (22,"Estres")]:
                for k, perdida in enumerate(mc[modelo]["perdidas_corte"]):
                    celda = f"U{fila+k}"
                    validar(w["Sorteos"][celda].value, -perdida, "Sorteos!"+celda)
            extra = {n: {"C15": mc["Rho"]["mc"], "C16": b["pnl_adverso_total"], "C17": b["holgura_limite"],
                         "C25": "Vigentes", "C20": b["v0"], "D20": b["fecha"], "C21": b["var_primer_orden"],
                         "C22": 20_000, "D22": 20_001, "C23": mc["Base"]["mc"]/b["limite"], "D23": b["limite"],
                         "D15": mc["Rho"]["mc"]/b["v0"], "D16": b["pnl_adverso_total"]/b["v0"], "D17": "Dentro"},
                     "Modelo": {"E10": b["v0"], "G20": b["put_unitaria"], "C25": b["delta"], "C26": b["gamma"],
                                "C27": b["vega"], "C30": b["tiempo_eur"], "C34": b["cuadratico"]},
                     "DGV": {"C13": b["var_primer_orden"], "C18": 0, "D18": 0},
                     "Estres": {"C21": 0, "F9": b["estres_solo_acciones"]["var"], "F10": b["estres_vol_imputada"]["var"]},
                     "Calibracion": {}, "MonteCarlo": {}, "Adverso": {"G24": "Dentro"}}
            for j, modelo in enumerate(["Base", "Rho", "Estres"], 18):
                lo, hi = mc[modelo]["ic95"]
                extra["MonteCarlo"].update({f"C{j}": lo, f"D{j}": mc[modelo]["mc"], f"E{j}": hi})
            for col, caso in (("C", "reciente"), ("D", "estres")):
                cf = controles["cornish_fisher"][caso]
                for fila, clave in ((44, "media"), (45, "desviacion"), (46, "asimetria"), (47, "z_cf"),
                                    (48, "var"), (50, "diferencia"), (51, "impacto")):
                    extra["Calibracion"][f"{col}{fila}"] = cf[clave]
            for k, matriz in [(12,"cov_10"), (24,"cov_10_rho_090")]:
                for j, fila in enumerate(b[matriz], k):
                    for col, valor in enumerate(fila, 3):
                        extra["Calibracion"][get_column_letter(col)+str(j)] = valor
        for hoja, puntos in extra.items():
            for cel, valor in puntos.items():
                validar(w[hoja][cel].value, valor, hoja+"!"+cel, 1e-12 if hoja=="Calibracion" and int(cel[1:]) < 40 else 1e-6)
        ficha["controles_adicionales"] = sum(len(p) for p in extra.values())
        informe[archivo.name] = ficha
        w.close()
        f.close()
    return informe


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--libros", type=Path, default=Path("."))
    p.add_argument("--ejecucion", type=Path, required=True)
    p.add_argument("--referencia", type=Path, help="Directorio opcional con los libros de la edición anterior")
    args = p.parse_args()
    informe = conciliar(args.libros, args.ejecucion, args.referencia)
    texto = json.dumps(informe, ensure_ascii=False, indent=2)+"\n"
    (args.ejecucion/"conciliacion.json").write_text(texto, encoding="utf-8")
    print(texto)
