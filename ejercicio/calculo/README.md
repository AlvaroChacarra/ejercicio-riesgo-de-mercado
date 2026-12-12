# Soporte de cálculo

La ejecución vigente **v1-03** aplica el [plan v1](../README.md) con los supuestos provisionales y ajustes registrados en la [bitácora](../BITACORA.md#registro-de-acometidas). [resolver.py](resolver.py) reproduce el caso base desde los originales. [auditar.py](auditar.py) recalcula las cifras principales de forma independiente y genera los contrastes.

## Reproducir

Desde la raíz del repositorio, con Python 3.13, NumPy 2.2.6, SciPy 1.17.1 y openpyxl 3.1.5:

```powershell
python ejercicio/calculo/resolver.py --escenarios 2000000 --salida ejercicio/ejecuciones/v1-03-reproduccion
python ejercicio/calculo/auditar.py --ejecucion ejercicio/ejecuciones/v1-03-reproduccion
```

Usa una ruta de salida nueva para conservar las ejecuciones anteriores. El script comprueba las huellas SHA-256 de los originales. Si falta algún adjunto, sigue las instrucciones del [catálogo](../../resources/README.md#recuperar-los-archivos-en-otro-clon). Monte Carlo usa el generador de NumPy con semilla 42. Las variantes base y de correlación comparten los sorteos independientes.

La memoria se reconstruye con Python y ReportLab, usando los resultados y el archivo de auditoría. [generar_memoria.py](generar_memoria.py)

```powershell
python ejercicio/calculo/generar_memoria.py ejercicio/ejecuciones/v1-03-reproduccion "Memoria - reproduccion.pdf"
```

## Evidencia de v1-03

| Archivo | Contenido |
| --- | --- |
| [Resultados y configuración](../ejecuciones/v1-03/resultados.json) | Métricas de ambos casos, carteras, griegas, matrices, controles y huellas de las fuentes. |
| [Escenarios históricos](../ejecuciones/v1-03/escenarios_historicos.csv) | 488 escenarios con filas de origen, shocks aplicados y P&L por posición, la variante sin Danone y la sensibilidad aislada a la divisa. |
| [Calibración reciente](../ejecuciones/v1-03/calibracion_reciente.csv) | 503 variaciones conjuntas con fechas, rendimientos simples y cambios absolutos de volatilidad en decimal. |
| [Ventanas de estrés](../ejecuciones/v1-03/ventanas_estres.csv) | 4.443 ventanas ordenadas con put, con acciones y con la sensibilidad al dato de 2022. |
| [Auditoría numérica](../ejecuciones/v1-03/auditoria.json) | Revaloración independiente, intervalos del cuantil y sensibilidades a horizonte, cobertura y modelo de estrés. |
| [Conciliación de Excel](../ejecuciones/v1-03/revision_excel.json) | Comparación con v1-02 y valores de las dos celdas que cambian. |

Los CSV usan punto decimal y punto y coma como separador de campos. Para abrirlos en Excel con configuración española, selecciona esos parámetros al importar.

Los archivos de v1-01 y v1-02 se conservan en los commits `fdf99b1` y `0a9de23`. Para recuperar una versión completa fuera de la carpeta de trabajo, usa `git archive --format=zip -o v1-02.zip 0a9de23`.
