# Riesgo de mercado · MEFC 2026

[Memoria y nota al comité](<Memoria - Riesgo de mercado.pdf>) · [Excel 1](<Caso 1 - VaR histórico.xlsx>) · [Excel 2](<Caso 2 - Riesgo de mercado.xlsx>)

El índice de la memoria enlaza cada apartado. El número de página devuelve al índice. Ambos libros abren en resultados. Los rótulos enlazan el cálculo y la celda B3 de cada hoja auxiliar vuelve al resumen.

| Apartado | Pág. | Respuesta | Comprobación en Excel |
| --- | --- | --- | --- |
| 1 · Preguntas 1–6 | 1 | `Resultados!B1:B6` | `Posiciones!F7` fija el nominal. `Escenarios!P9:R496` contiene los resultados con Danone, sin Danone y solo divisa. `Cuantiles!B36:G37` identifica los dos días de corte. |
| 1 · Preguntas 7–10 | 1 | `Resultados!B7:C8` | `Cuantiles!C19:F24` separa VaR individual de aportación. `Sensibilidad!B6:H10` recalcula la cartera sin cada activo. `B15:H17` compara los shocks de tipos a un año. |
| 2a · Valoración | 2 | `PlantillaResultados!C5:D5` y `C8:D8` | `Modelo!G20` valora la put. `Calibracion!C12:E14` estima la covarianza. `DGV!C13:C17` compara primer orden y DGV. El impacto se divide por el valor inicial de `Modelo!E10`. `Calibracion!C48:D49` contrasta Cornish-Fisher con integración. |
| 2a · Simulación | 3 | `C6:D6` | `Sorteos!F10:U11` revalora los dos vectores del cuantil. `MonteCarlo!H9` interpola las pérdidas y `C18:E18` muestra el intervalo al 95 %. |
| 2b · Correlación | 3 | `C15:D15` | `Calibracion!F19:H21` muestra la matriz alternativa. `MonteCarlo!C24` mide el incremento del VaR. |
| 2c · Estrés | 4 | `C11:D12` | `Estres!C7:G10` selecciona la ventana, `Cambios!G9:K259` reconstruye los 251 cambios y `DGV!D16` calcula el VaR. La diferencia en `Estres!C21` debe ser cero al céntimo. |
| 2d · Escenario | 4 | `C16:D16` | `Adverso!C15:H17` atribuye el resultado por posición y compara tres cambios de volatilidad. |
| 2e · Comité | 5 | `C17:D17` y `C23:D23` | `Adverso!C24:G24` compara el VaR habitual con el límite. |

## Criterios de lectura

El VaR expresa una pérdida positiva. Los resultados de escenarios conservan su signo.

**Caso 1.** El VaR a una sesión incluye el corto de Danone de `Cartera!A5`. El millón del bono es su valor de mercado. Las aportaciones se calculan sobre los mismos dos escenarios y suman el VaR. El incremental de cada activo mide cuánto baja el VaR si se elimina la posición y se reordenan los resultados. Un valor negativo indica que retirarla eleva el riesgo.

**Caso 2.** La covarianza se escala a diez sesiones y se restan diez días naturales al plazo de la put. El impacto se mide como primer orden menos DGV, en euros y sobre el valor inicial. El estrés de `Estres!F7` conserva el 10,464 % original de `Datos_ejercicio!E942`. Solo `Estres!F10` usa la media vecina como control. En la página 4 se selecciona la peor ventana por DGV. En la página 5 se aplica esa misma covarianza a Monte Carlo para comparar con el VaR habitual del comité.

Python ordena los dos millones de simulaciones y puntúa las 4.443 ventanas. Excel recibe los vectores seleccionados y las tres series de VaR por ventana, revalora los sorteos de corte y recalcula la ventana ganadora. Los ficheros `contraste.json` y `auditoria.json` documentan el control por integración, el escenario sin put y las sensibilidades.

**Referencias docentes.** Plantillas VaR_Varios-AFI y MEFC Datos ejercicios riesgo mercado 2026. Convención de percentil y cola de Knop, hoja RVFX. Cortés, simulación y aproximaciones, págs. 20–28 y 42–53, y estrés, págs. 79–83.

[Reproducción y archivos de cálculo](../../calculo/README.md)
