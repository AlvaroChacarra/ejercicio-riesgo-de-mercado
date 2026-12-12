"""Revisa navegación y referencias de las copias v1-01 sin recalcular sus celdas."""

import argparse
import json
from copy import copy
from pathlib import Path
from warnings import catch_warnings, filterwarnings
from zipfile import ZipFile

from lxml import etree
from openpyxl import load_workbook

LIBROS = ("Caso 1 - VaR histórico.xlsx", "Caso 2 - Riesgo de mercado.xlsx")
LIBRO = "xl/workbook.xml"
RELACIONES = "xl/_rels/workbook.xml.rels"
TIPOS = "[Content_Types].xml"
VINCULO = "xl/externalLinks/externalLink1.xml"
VINCULO_REL = "xl/externalLinks/_rels/externalLink1.xml.rels"


def serializar(xml):
    return etree.tostring(xml, encoding="UTF-8", xml_declaration=True, standalone=True)


def retirar_vinculo(source):
    workbook = etree.fromstring(source.read(LIBRO))
    nombres = workbook.find("{*}definedNames")
    nombre = nombres.find("{*}definedName")
    assert len(nombres) == 1 and nombre.get("name") == "SpreadsheetBuilder_2"
    assert nombre.get("hidden") == "1" and nombre.text == "[1]Sheet1!#REF!"
    for part in source.namelist():
        if part.startswith("xl/worksheets/") and part.endswith(".xml"):
            hoja = etree.fromstring(source.read(part))
            for formula in hoja.findall(".//{*}f"):
                valor = (formula.text or "").lower()
                assert "[1]" not in valor and "spreadsheetbuilder_2" not in valor
    workbook.remove(nombres)
    workbook.remove(workbook.find("{*}externalReferences"))
    rels = etree.fromstring(source.read(RELACIONES))
    enlace = next(x for x in rels if x.get("Target") == "externalLinks/externalLink1.xml")
    rels.remove(enlace)
    tipos = etree.fromstring(source.read(TIPOS))
    tipos.remove(next(x for x in tipos if x.get("PartName") == "/" + VINCULO))
    return {LIBRO: serializar(workbook), RELACIONES: serializar(rels), TIPOS: serializar(tipos)}, {VINCULO, VINCULO_REL}


def mostrar_resultados(source):
    workbook = etree.fromstring(source.read(LIBRO))
    hojas = workbook.find("{*}sheets")
    assert [s.get("name") for s in hojas] == ["Datos_ejercicio", "PlantillaResultados"]
    vista = workbook.find(".//{*}workbookView")
    vista.set("activeTab", "1")
    cambios = {LIBRO: serializar(workbook)}
    for i, destino in enumerate(("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml")):
        hoja = etree.fromstring(source.read(destino))
        hoja.find(".//{*}sheetView").set("tabSelected", str(i))
        cambios[destino] = serializar(hoja)
    return cambios, set()


def validar(anterior, actual, resultado):
    with catch_warnings():
        filterwarnings("ignore", message="Unknown extension is not supported and will be removed")
        for data_only in (True, False):
            antes = load_workbook(anterior, read_only=True, data_only=data_only)
            despues = load_workbook(actual, read_only=True, data_only=data_only)
            try:
                assert despues.active.title == resultado and antes.sheetnames == despues.sheetnames
                assert not despues._external_links
                for nombre in antes.sheetnames:
                    assert list(antes[nombre].values) == list(despues[nombre].values)
            finally:
                antes.close()
                despues.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anterior", type=Path, required=True)
    parser.add_argument("--entrega", type=Path, required=True)
    parser.add_argument("--ejecucion", type=Path, required=True)
    args = parser.parse_args()
    assert args.anterior.resolve() != args.entrega.resolve()
    args.entrega.mkdir(parents=True, exist_ok=True)
    informe = []
    for nombre, revisar, hoja in zip(LIBROS, (retirar_vinculo, mostrar_resultados),
                                    ("Resultados", "PlantillaResultados"), strict=True):
        anterior, actual = args.anterior / nombre, args.entrega / nombre
        with ZipFile(anterior) as source:
            cambios, retirar = revisar(source)
            with ZipFile(actual, "w") as target:
                for item in source.infolist():
                    if item.filename not in retirar:
                        target.writestr(copy(item), cambios.get(item.filename, source.read(item)))
            with ZipFile(actual) as target:
                assert target.testzip() is None
                assert set(source.namelist()) - set(target.namelist()) == retirar
                assert {n for n in target.namelist() if source.read(n) != target.read(n)} == cambios.keys()
        validar(anterior, actual, hoja)
        informe.append({"archivo": nombre, "hoja_activa": hoja, "datos_y_formulas_identicos_a_v1_01": True,
                        "partes_actualizadas": sorted(cambios), "partes_retiradas": sorted(retirar)})
    (args.ejecucion/"revision_excel.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2)
                                                      + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
