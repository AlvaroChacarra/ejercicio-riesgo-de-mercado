# Catálogo de recursos

Los cinco adjuntos aportan 17 archivos únicos de trabajo. Los tres archivos sueltos coinciden byte a byte con los tres miembros equivalentes del ZIP de Alexandra. Se conservó una copia de cada uno, con el nombre que usa el enunciado.

## Fuentes del ejercicio

| Autoridad | Contenido | Archivo local |
| --- | --- | --- |
| Enunciado | Pág. 1 para entregables, caso 1 y comienzo del 2a. Pág. 2 para el resto del 2a y los apartados 2b–e. | [Afi_MEFC_EjercicioRiesgoMercado_2026.pdf](originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf) |
| Datos y plantilla del caso 1 | Cartera, curva cupón cero, EURUSD, Apple, Danone y celdas de resultados. | [VaR_Varios-AFI.xlsx](originales/VaR_Varios-AFI.xlsx) |
| Datos y plantilla del caso 2 | Histórico común de BBVA, Telefónica y volatilidad implícita a seis meses, más plantilla de resultados. | [MEFC Datos ejercicios riesgo mercado 2026.xlsx](<originales/MEFC Datos ejercicios riesgo mercado 2026.xlsx>) |

### Caso 1 · Localizadores y unidades

| Hoja y rango | Contenido comprobado |
| --- | --- |
| `Cartera!A2:A5` | Bono bullet de cinco años con cupón anual del 3%, largo en USD, largo en Apple y corto en Danone. `A5` es la única posición de esta hoja ausente en la lista del PDF. |
| `Series!B2:I2` | Estado inicial. TCC a 1–5 años en decimal, EURUSD en USD por EUR, Apple en USD por acción y Danone en EUR por acción. `G2:I2` referencia la última observación. |
| `Series!A5:I493` | 489 observaciones conjuntas completas, en orden por índice del 1 al 489. Los TCC históricos están en unidades porcentuales. Por ejemplo, `F493 = 2,87686` equivale a `F2 = 0,0287686`. Dividir el histórico por 100 antes de obtener los cambios de curva. |
| `Resultados!B1:B8` y `C7:C8` | Diez celdas amarillas. `B7:B8` contienen los nombres de los activos solicitados y `C7:C8` sus aportaciones. |

El libro contiene un vínculo externo en el paquete Excel. Las fórmulas visibles de las tres hojas se revisaron sin actualizar el vínculo. Para el análisis bastan los datos locales de `Series` y `Cartera`.

### Caso 2 · Localizadores y unidades

| Hoja y rango | Contenido comprobado |
| --- | --- |
| `Datos_ejercicio!B4:E4697` | 4.694 fechas de negocio distintas del 02/01/2008 al 15/05/2026, en orden descendente. Las tres series comparten fechas y sus niveles son numéricos, completos y positivos. `C` es BBVA, `D` Telefónica y `E` volatilidad implícita de BBVA a seis meses. |
| `Datos_ejercicio!B4:E507` | 504 niveles del 24/05/2024 al 15/05/2026. Ordenar de más antiguo a más reciente para calcular 503 variaciones. |
| `Datos_ejercicio!C4:E4` | BBVA a 18,875 EUR, Telefónica a 3,944 EUR y volatilidad implícita guardada como `0,31807` y mostrada como porcentaje. |
| `PlantillaResultados!C5:D6` | VaR reciente paramétrico y Monte Carlo, en euros y porcentaje. |
| `PlantillaResultados!C8:D8` | Impacto de aproximación de primer orden, en euros y porcentaje. |
| `PlantillaResultados!C11:D12` | VaR estresado en euros y porcentaje, más las fechas de inicio y fin que sustituirán los rótulos `F. Inicio` y `F. Fin`. |

## Material de Alexandra Cortés

Procede de `Alexandra Cortés - Riesgos de mercados-20261212.zip`. El libro de backtesting está en el ZIP principal y los otros seis archivos dentro de `MEFC._Riesgo_de_mercado.zip`.

| Utilidad | Ubicación o sección | Archivo local |
| --- | --- | --- |
| Varianzas-covarianzas y Monte Carlo correlacionado | Págs. 10–19 y 20–28. Usar el ejemplo normal del curso para el caso 2. | [Afi_MEFC_RiesgoMercado_2026.pdf](docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf) |
| Bono, convexidad, contribuciones y estrés | En el mismo PDF, págs. 30–40 para renta fija, 42–53 para delta-gamma, 64–68 para contribuciones, 70–77 para backtesting y 79–83 para estrés. | [Afi_MEFC_RiesgoMercado_2026.pdf](docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf) |
| Control lineal de VaR y efecto de correlación | `Datos` e `Informe`. Aplicable al control del caso 2 sin gamma o sin put, según el contraste. | [1.Paramétrico_cartera_rho.xlsx](<docencia/alexandra-cortes/1.Paramétrico_cartera_rho.xlsx>) |
| Generación de normales correlacionadas | `MC_Normal`, con matriz de Cholesky y esquema de revaloración. `MC_T` ejemplifica una distribución distinta. | [2. Simulación Montecarlo.xlsm](<docencia/alexandra-cortes/2. Simulación Montecarlo.xlsm>) |
| Duración y sensibilidades de renta fija | `Bonos`, para contrastar orden de magnitud y dirección del efecto de los tipos. | [3. Cartera bonos duracion.xlsx](<docencia/alexandra-cortes/3. Cartera bonos duracion.xlsx>) |
| Mapeo por tramos de curva | `Calculos` y `MATRIZ`, para contrastar la relación entre flujos y tipos. | [4. VaR Bono por sensibilidades.xlsx](<docencia/alexandra-cortes/4. VaR Bono por sensibilidades.xlsx>) |
| Comparación de valorización y aproximaciones de derivados | `Una opción` y `Varias opciones`. El caso 2 requiere añadir vega y especificar el efecto temporal. | [5. VaR aprox Delta-Gamma.xlsm](<docencia/alexandra-cortes/5. VaR aprox Delta-Gamma.xlsm>) |
| Ejemplo de validación y backtesting | `Calculos` y `Datos`. Consulta para la sección de limitaciones o la nota al comité. | [6. Validacion.Backtesting_SOL.xlsm](<docencia/alexandra-cortes/6. Validacion.Backtesting_SOL.xlsm>) |

## Material de Roberto Knop

Procede de `Roberto Knop - Riesgo de mercado-20261212.zip`.

| Utilidad | Ubicación o sección | Archivo local |
| --- | --- | --- |
| Definición de las colas y simulación histórica | Págs. 10–12 para Expected Shortfall, 15–16 para EaR y 29–37 para revaloración y escenarios de igual peso. | [VAR_AGE_MEFC.pdf](docencia/roberto-knop/VAR_AGE_MEFC.pdf) |
| Ejemplos de simulación histórica por instrumento | `RVFXTI`, `RVFX` y `BONO` son los más cercanos al caso 1. Ambas versiones incluyen también `RV`, `FRA`, `Futuro` y `Opción`. | [VaR_Varios231026.xlsm](docencia/roberto-knop/VaR_Varios231026.xlsm) y [VaR_Varios.xlsm](docencia/roberto-knop/VaR_Varios.xlsm) |
| Carteras de acciones e históricos de ejemplo | `Precios` y `Posiciones`. Útiles para contrastar el formato de los escenarios por cartera. | [VaR_spain.xlsx](docencia/roberto-knop/VaR_spain.xlsx), [VaR_US.xlsx](docencia/roberto-knop/VaR_US.xlsx) y [VaR_US231026.xlsx](docencia/roberto-knop/VaR_US231026.xlsx) |
| Acceso a una aplicación docente | El Word contiene un enlace web. El acceso a la aplicación no se pudo verificar desde esta sesión y el plan de cálculo funciona con los adjuntos locales. | [Aplicación web.docx](<docencia/roberto-knop/Aplicación web.docx>) |

## Consultas metodológicas complementarias

- Comparación entre aproximación delta-gamma y revaloración por Monte Carlo para derivados. [Glasserman, Heidelberger y Shahabuddin, *Efficient Monte Carlo Methods for Value-at-Risk*](https://business.columbia.edu/faculty/research/efficient-monte-carlo-methods-value-risk)
- Referencia para la definición y reparación de matrices de correlación semidefinidas positivas, si un cambio de datos hace inviable la correlación solicitada. [Higham, *Computing the Nearest Correlation Matrix*](https://eprints.maths.manchester.ac.uk/232/1/covered/MIMS_ep2006_70.pdf)

## Recuperar los archivos en otro clon

1. Copia los tres adjuntos sueltos a `resources/originales/` con los nombres de la primera columna. Quita el sufijo de descarga `(1)` o `(2)` según corresponda.
2. Pon `6. Validacion.Backtesting_SOL.xlsm` y los seis miembros del ZIP anidado `MEFC._Riesgo_de_mercado.zip` en `resources/docencia/alexandra-cortes/`. Usa las copias del paso 1 para el PDF y los dos Excel del ZIP principal.
3. Extrae los siete miembros del ZIP de Roberto en `resources/docencia/roberto-knop/`.
4. Comprueba los SHA-256 de los tres archivos oficiales con `Get-FileHash -LiteralPath 'resources/originales/<archivo>' -Algorithm SHA256`, sustituyendo `<archivo>` por el nombre completo.

| Archivo | SHA-256 |
| --- | --- |
| `Afi_MEFC_EjercicioRiesgoMercado_2026.pdf` | `0cbb72761e57fcf28c20391fc2c39e62929581752e5ebb2a0102f8f463c34e29` |
| `VaR_Varios-AFI.xlsx` | `c798db7201c22372037f68c42f11bd076b51ee309bda7ff18040b94c38ab3307` |
| `MEFC Datos ejercicios riesgo mercado 2026.xlsx` | `4b55bc6ca0d72bff0ce39e416a92a76151435766ac74f8a8396cb0961d265f27` |
