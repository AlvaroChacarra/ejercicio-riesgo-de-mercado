# Soporte de cálculo

Las ejecuciones **v1-01** y **v1-02** aplican el [plan v1](../README.md) con los supuestos provisionales de la [bitácora](../BITACORA.md#consulta-a-alexandra-cortés). El cálculo se reproduce desde los originales con [resolver.py](resolver.py). La auditoría de la segunda ejecución se reproduce con [auditar.py](auditar.py).

## Reproducir

Desde la raíz del repositorio, con Python 3.13, NumPy 2.2.6, SciPy 1.17.1 y openpyxl 3.1.5:

```powershell
python ejercicio/calculo/resolver.py --salida ejercicio/ejecuciones/v1-02-reproduccion
python ejercicio/calculo/auditar.py --ejecucion ejercicio/ejecuciones/v1-02-reproduccion
```

Usa una ruta de salida nueva para conservar las ejecuciones anteriores. El script comprueba las huellas SHA-256 de los originales. Si falta algún adjunto, sigue las instrucciones del [catálogo](../../resources/README.md#recuperar-los-archivos-en-otro-clon). Monte Carlo usa el generador de NumPy con semilla 42. Las variantes base y de correlación comparten los sorteos independientes.

Para reproducir la revisión de las copias Excel, usa también lxml y la ejecución v1-01 como entrada. [revisar_excel.py](revisar_excel.py)

```powershell
python ejercicio/calculo/revisar_excel.py --anterior ejercicio/entrega/v1-01 --entrega ejercicio/entrega/v1-02-reproduccion --ejecucion ejercicio/ejecuciones/v1-02-reproduccion
```

## Evidencia de v1-02

| Archivo | Contenido |
| --- | --- |
| [Resultados y configuración](../ejecuciones/v1-02/resultados.json) | Métricas de ambos casos, carteras, griegas, matrices, controles y huellas de las fuentes. |
| [Escenarios históricos](../ejecuciones/v1-02/escenarios_historicos.csv) | 488 escenarios con filas de origen, shocks aplicados y P&L por posición. Incluye la variante sin Danone y el componente de divisa aislado. |
| [Calibración reciente](../ejecuciones/v1-02/calibracion_reciente.csv) | 503 variaciones conjuntas con sus fechas, rendimientos simples y cambios absolutos de volatilidad en decimal. |
| [Ventanas de estrés](../ejecuciones/v1-02/ventanas_estres.csv) | 4.443 ventanas y clasificación para la cartera con put, la cartera de acciones y la sensibilidad al dato de volatilidad de 2022. |
| [Auditoría numérica](../ejecuciones/v1-02/auditoria.json) | Percentiles reimplementados, cuantil paramétrico condicionado en el componente lineal, intervalos Monte Carlo y sensibilidades. |
| [Auditoría de Excel](../ejecuciones/v1-02/revision_excel.json) | Verificación de hojas activas, partes modificadas e igualdad de datos y fórmulas frente a v1-01. |

Los CSV usan punto decimal y punto y coma como separador de campos. Para abrirlos en Excel con configuración española, selecciona esos parámetros al importar.
