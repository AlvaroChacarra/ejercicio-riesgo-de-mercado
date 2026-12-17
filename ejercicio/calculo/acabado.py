"""Fija vista, navegación y página A4 tras exportar libros.mjs. Mantiene fórmulas y datos."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as xml

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
NAVEGACION = {
    "Resultados": {
        "A1": "Cuantiles!B6", "A2": "Cuantiles!B35", "A3": "Escenarios!R8",
        "A4": "Cuantiles!B9", "A5": "Cuantiles!B10", "A6": "Cuantiles!B11",
        "A7": "Cuantiles!B19", "A8": "Cuantiles!B19", "A17": "Cuantiles!B32",
        "A19": "Sensibilidad!B5", "A18": "Cuantiles!F22", "A21": "Cuantiles!B23", "A13": "Posiciones!B5", "A14": "Cuantiles!B6",
    },
    "PlantillaResultados": {
        "B5": "DGV!B6", "B6": "MonteCarlo!B6", "B8": "DGV!B13", "B11": "Estres!B6",
        "B12": "Ventanas!B3107", "B15": "MonteCarlo!B22", "B16": "Adverso!B5",
        "B17": "Adverso!B22", "B20": "Modelo!B5", "B21": "DGV!B13", "B22": "Sorteos!B8",
        "B23": "Adverso!B22", "B25": "Ejecucion!B5", "B27": "Calibracion!B42",
    },
}
AREAS = {"Resultados": "D21", "PlantillaResultados": "D27", "Modelo": "G37", "Posiciones": "G30",
         "Sensibilidad": "H510", "Calibracion": "H54", "Cuantiles": "G39", "MonteCarlo": "H30", "Estres": "G26",
         "Adverso": "H31", "Ejecucion": "G31", "Sorteos": "U27", "DGV": "P165",
         "Escenarios": "R496", "Cambios": "K511", "Ventanas": "G4451"}
LARGAS = {"Sensibilidad", "DGV", "Escenarios", "Cambios", "Ventanas"}


def anotar(raiz, nombre, resultado):
    props = raiz.find(NS+"sheetPr")
    # El exportador puede heredar la configuración de impresión de la plantilla.
    for nodo in props.findall(NS+"pageSetUpPr"):
        props.remove(nodo)
    xml.SubElement(props, NS+"pageSetUpPr", fitToPage="1")
    for tag in ("pageSetup", "printOptions", "hyperlinks"):
        for nodo in raiz.findall(NS+tag):
            raiz.remove(nodo)
    view = raiz.find(NS+"sheetViews")[0]
    view.set("tabSelected", "1" if nombre == resultado else "0")
    view.set("zoomScale", "95" if nombre != resultado else "105")
    margen = raiz.find(NS+"pageMargins")
    if margen is None:
        margen = xml.SubElement(raiz, NS+"pageMargins")
    enlaces = xml.Element(NS+"hyperlinks")
    for celda, destino in NAVEGACION.get(nombre, {"B3": resultado+"!A1"}).items():
        hoja, ref = destino.split("!")
        xml.SubElement(enlaces, NS+"hyperlink", ref=celda, location=f"'{hoja}'!{ref}",
                       tooltip="Ir a "+destino)
    margen.addprevious(enlaces)
    margen.addprevious(xml.Element(NS+"printOptions", horizontalCentered="1"))
    margen.attrib.update(dict(left="0.35", right="0.35", top="0.45", bottom="0.45",
                              header="0.2", footer="0.2"))
    apaisado = nombre in NAVEGACION or nombre in LARGAS - {"Sensibilidad"} or nombre == "Sorteos"
    margen.addnext(xml.Element(NS+"pageSetup", paperSize="9",
                               orientation="landscape" if apaisado else "portrait",
                               fitToWidth="1", fitToHeight="0" if nombre in LARGAS else "1"))


def guardar(entrada, destino):
    with ZipFile(entrada) as src, ZipFile(destino / entrada.name, "w", ZIP_DEFLATED) as out:
        libro = xml.fromstring(src.read("xl/workbook.xml"))
        hojas = libro.find(NS+"sheets")
        nombres = [s.get("name") for s in hojas]
        resultado = next(s for s in nombres if s in NAVEGACION)
        for nodo in libro.findall(NS+"bookViews"):
            libro.remove(nodo)
        vista = xml.Element(NS+"bookViews")
        xml.SubElement(vista, NS+"workbookView", activeTab=str(nombres.index(resultado)))
        hojas.addprevious(vista)
        areas = libro.find(NS+"definedNames")
        if areas is None:
            areas = xml.Element(NS+"definedNames")
            hojas.addnext(areas)
        for area in list(areas):
            if area.get("name") in {"_xlnm.Print_Area", "_xlnm.Print_Titles"}:
                areas.remove(area)
        calc = libro.find(NS+"calcPr")
        if calc is None:
            calc = xml.SubElement(libro, NS+"calcPr")
        calc.attrib.update(dict(calcMode="autoNoTable", iterate="1", iterateCount="100",
                                iterateDelta="0.001", fullCalcOnLoad="1"))
        for i, nombre in enumerate(nombres):
            if nombre not in AREAS:
                continue
            fin = AREAS[nombre]
            xml.SubElement(areas, NS+"definedName", name="_xlnm.Print_Area", localSheetId=str(i)).text = (
                f"'{nombre}'!$A$1:${fin[0]}${fin[1:]}")
            if nombre in LARGAS - {"DGV"}:
                xml.SubElement(areas, NS+"definedName", name="_xlnm.Print_Titles",
                               localSheetId=str(i)).text = f"'{nombre}'!$22:$22" if nombre == "Sensibilidad" else f"'{nombre}'!$8:$8"
        for archivo in src.namelist():
            def bytes_xml(obj):
                return xml.tostring(obj, encoding="UTF-8", xml_declaration=True)
            data = src.read(archivo)
            if archivo == "xl/workbook.xml":
                data = bytes_xml(libro)
            elif archivo.startswith("xl/worksheets/sheet") and archivo.endswith(".xml"):
                nombre = nombres[int(Path(archivo).stem[5:])-1]
                if nombre in AREAS:
                    raiz = xml.fromstring(data)
                    anotar(raiz, nombre, resultado)
                    data = bytes_xml(raiz)
            out.writestr(archivo, data)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("entrada", type=Path)
    p.add_argument("destino", type=Path)
    args = p.parse_args()
    args.destino.mkdir(exist_ok=True, parents=True)
    for origen in sorted(args.entrada.glob("Caso *.xlsx")):
        if origen.resolve().parent == args.destino.resolve():
            raise ValueError("Se necesita un directorio de destino diferente al de entrada")
        guardar(origen, args.destino)
