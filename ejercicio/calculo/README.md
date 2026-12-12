# Soporte de cálculo

La ejecución **v1-01** aplica el [plan v1](../README.md) con los supuestos provisionales de la [bitácora](../BITACORA.md#consulta-a-alexandra-cortés). Las plantillas son copias con los resultados de esta ejecución. El cálculo se reproduce desde los originales con [resolver.py](resolver.py).

## Reproducir

Desde la raíz del repositorio, con Python 3.13, NumPy 2.2.6, SciPy 1.17.1 y openpyxl 3.1.5:

```powershell
python ejercicio/calculo/resolver.py --salida ejercicio/ejecuciones/v1-01-reproduccion
```

Usa una ruta de salida nueva para conservar las ejecuciones anteriores. El script comprueba las huellas SHA-256 de los originales. Si falta algún adjunto, sigue las instrucciones del [catálogo](../../resources/README.md#recuperar-los-archivos-en-otro-clon). Monte Carlo usa el generador de NumPy con semilla 42. Las variantes base y de correlación comparten los sorteos independientes.

## Evidencia de v1-01

| Archivo | Contenido |
| --- | --- |
| [Resultados y configuración](../ejecuciones/v1-01/resultados.json) | Métricas de ambos casos, carteras, griegas, matrices, controles y huellas de las fuentes. |
| [Escenarios históricos](../ejecuciones/v1-01/escenarios_historicos.csv) | 488 escenarios con filas de origen, shocks aplicados y P&L por posición. Incluye la variante sin Danone y el componente de divisa aislado. |
| [Calibración reciente](../ejecuciones/v1-01/calibracion_reciente.csv) | 503 variaciones conjuntas con sus fechas, rendimientos simples y cambios absolutos de volatilidad en decimal. |
| [Ventanas de estrés](../ejecuciones/v1-01/ventanas_estres.csv) | 4.443 ventanas y clasificación para la cartera con put, la cartera de acciones y la sensibilidad al dato de volatilidad de 2022. |
| [Conciliación de Excel](../ejecuciones/v1-01/conciliacion_excel.json) | Celdas cumplimentadas, valores reabiertos y comprobación de las hojas fuente. |

Los CSV usan punto decimal y punto y coma como separador de campos. Para abrirlos en Excel con configuración española, selecciona esos parámetros al importar.
