"""Genera un único ZIP de corrección desde una reproducción de v1-04 ya verificada."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from verificar_entrega import conciliar

CALCULO = Path(__file__).resolve().parent
ENTREGA = CALCULO.parent/"entrega"/"edicion-v1-04"
ANTERIOR = ENTREGA.parent/"edicion-v1-03"
INSTRUCCIONES = """# Cálculo y controles

Los dos Excel se pueden abrir directamente. Para repetir el cálculo basta con los libros y los programas de esta carpeta. No se requieren macros, servicios externos ni ficheros adicionales de la asignatura.

Desde la carpeta raíz del ZIP descomprimido, con Python 3.12 y una carpeta de salida nueva, ejecutar los siguientes comandos.

```console
python -m pip install -r Calculo/requirements.txt
python Calculo/contrastar.py --libros . --salida replica
python Calculo/verificar_entrega.py --libros . --ejecucion replica
```

El primer programa usa exclusivamente las hojas de partida y las condiciones del ejercicio. Recalcula la distribución histórica, las griegas, las matrices, las ventanas y dos millones de sorteos con semilla 42. El segundo compara los valores almacenados en las hojas con esa ejecución. Para comprobar la entrega, usar los libros tal como se recibieron. El código reproduce las posiciones prescritas y no importa ediciones de las celdas de hipótesis.

## Cómo recorrer la evidencia

- `escenarios_historicos.csv` vincula cada P&G con las dos filas de Series. `calibracion_reciente.csv` contiene los 503 cambios diarios.
- `ventanas_estres.csv` recoge las fechas y los tres rankings. `sorteos.csv` identifica los vectores que fijan los cuantiles y los intervalos de simulación. Los CSV usan punto decimal y punto y coma como separador.
- `recalculo.json` reúne parámetros y resultados. `contraste.json` incluye la revaloración completa por integración y las comprobaciones del percentil. `auditoria.json` incluye las sensibilidades de horizonte, cartera sin put y volatilidad. `conciliacion.json` resume la revisión de las celdas y las series.
- Para regenerar la memoria se necesita además ReportLab 4.4.9 y una fuente compatible. Con Lato Regular y Bold en la carpeta de trabajo, ejecutar `python Calculo/memoria_entrega.py replica Memoria.pdf`.

Los intervalos de Monte Carlo miden incertidumbre de simulación bajo un modelo fijo. Las variaciones numéricas de plataforma se comparan con tolerancia, antes de redondear a céntimos.
"""


def empaquetar(ejecucion, salida):
    control = conciliar(ENTREGA, ejecucion, ANTERIOR)
    datos = json.loads((ejecucion/"recalculo.json").read_text(encoding="utf-8"))
    for archivo, huella in datos["fuentes_sha256"].items():
        if sha256((ENTREGA/archivo).read_bytes()).hexdigest() != huella:
            raise ValueError(f"{archivo} ha cambiado desde el cálculo")
    guia = (ENTREGA/"Mapa de corrección.md").read_text(encoding="utf-8")
    guia = guia.replace("../../calculo/README.md", "Calculo/README.md")
    salida.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(salida, "x", ZIP_DEFLATED) as z:
        for nombre in ["Memoria - Riesgo de mercado.pdf", *datos["libros"]]:
            z.write(ENTREGA/nombre, nombre)
        z.writestr("Mapa de corrección.md", guia)
        z.writestr("Calculo/README.md", INSTRUCCIONES)
        z.writestr("Calculo/conciliacion.json", json.dumps(control, ensure_ascii=False, indent=2)+"\n")
        for nombre in ["resolver.py", "auditar.py", "contrastar.py", "verificar_entrega.py",
                       "memoria_entrega.py", "requirements.txt"]:
            z.write(CALCULO/nombre, "Calculo/"+nombre)
        for nombre in ["escenarios_historicos.csv", "calibracion_reciente.csv", "ventanas_estres.csv",
                       "sorteos.csv", "recalculo.json", "contraste.json", "auditoria.json"]:
            z.write(ejecucion/nombre, "Calculo/"+nombre)
    print(salida)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ejecucion", type=Path)
    p.add_argument("salida", type=Path)
    args = p.parse_args()
    empaquetar(args.ejecucion, args.salida)
