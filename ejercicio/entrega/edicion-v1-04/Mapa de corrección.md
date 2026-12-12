# MEFC 2026 · Riesgo de mercado

[Memoria y nota al comité](<Memoria - Riesgo de mercado.pdf>) · [Excel 1](<Caso 1 - VaR histórico.xlsx>) · [Excel 2](<Caso 2 - Riesgo de mercado.xlsx>)

La memoria sigue el orden del ejercicio. Ambos libros abren en resultados. Los rótulos de las respuestas llevan al cálculo y el nombre de cada hoja auxiliar en `B3` devuelve a la plantilla. Los importes se expresan en euros. Un VaR positivo representa una pérdida. El P&G conserva su signo.

| Apartado | Pág. | Respuesta en la plantilla | Cómo comprobarla |
| --- | --- | --- | --- |
| 1 · Preguntas 1–6 | 1 | `Resultados!B1:B6` | `Posiciones!F7` fija el nominal. Las 488 filas de `Escenarios` alimentan `Cuantiles!C7:G14`. La columna R aísla el cambio de divisa de Apple y del efectivo. |
| 1 · Preguntas 7–10 | 1 | `Resultados!B7:C8` | `Cuantiles!C19:C22` ordena por VaR individual. Los pesos de los puestos 24 y 25 se aplican al P&G de cada posición. `F24:G24` debe dar cero en ambas carteras. |
| 2a · Valoración y primer orden | 2 | `PlantillaResultados!C5:D5` y `C8:D8` | `Modelo!G20` valora la put. `Cambios` y `Calibracion` producen la covarianza. `DGV!C13-C16` es el impacto de quitar gamma. El denominador de D8 es `Modelo!E10`. |
| 2a · Monte Carlo | 3 | `PlantillaResultados!C6:D6` | `Sorteos!F10:U11` permite revalorar los dos vectores que fijan el cuantil. `MonteCarlo!H9` interpola sus resultados. `C18:E18` muestra el intervalo por simulación. |
| 2b · Correlación | 3 | `PlantillaResultados!C15` | `Calibracion!F19:H21` mantiene las otras dos correlaciones. `MonteCarlo!C24` mide el incremento de VaR. |
| 2c · Estrés | 4 | `PlantillaResultados!C11:D12` | `Estres!C7:G10` selecciona las ventanas. `Cambios!G9:K259` reconstruye los 251 cambios de la ganadora. `DGV!D16` vuelve a calcular su VaR. `Estres!C21` concilia ambos métodos. |
| 2d · Escenario | 4 | `PlantillaResultados!C16` | `Adverso!C15:F17` descompone el P&G con tres hipótesis de volatilidad. El movimiento de +10 puntos lleva el 31,807 % al 41,807 %. |
| 2e · Comité | 5 | `PlantillaResultados!C17` | `Adverso!C24:G24` compara el Monte Carlo reciente con el límite de 250.000 €. |

## Alcance del cálculo

- **Caso 1.** La hoja Cartera añade la posición corta de Danone. La columna D de Cuantiles conserva la variante de tres posiciones. El millón del bono es su valor actual y cada par consecutivo de Series representa una sesión.
- **Caso 2.** Se escalan diez sesiones de covarianza y se restan diez días naturales al plazo de la put. Los porcentajes de la plantilla usan el valor inicial de la cartera. Solo el consumo del límite utiliza 250.000 € como denominador.
- **Excel y Python.** Las respuestas son fórmulas. Python ordena dos millones de escenarios por modelo y calcula la tabla de 4.443 ventanas. Los únicos bloques de resultados intermedios que Excel toma de esa ejecución son las normales e identificadores de `Sorteos!B9:H24` y los tres VaR por ventana de `Ventanas!D9:F4451`. Excel revalora los sorteos del cuantil y reconstruye la ventana seleccionada desde los precios diarios.
- **Prueba de sensibilidad.** En una copia, poner `Posiciones!C10` a cero reduce el VaR a 25.499,89 €. En el segundo libro se pueden probar directamente los shocks de `Adverso` y el límite de `Modelo!G15`. Si se modifica la cartera o la calibración, `Ejecucion!C24` indica cuándo hay que volver a estimar rangos y ventanas. El código adjunto reproduce la especificación del ejercicio.

**Referencias del curso.** Plantillas VaR_Varios-AFI y MEFC Datos ejercicios riesgo mercado 2026. Convención de percentil y cola de Knop, hoja RVFX. Apuntes de Cortés sobre simulación y aproximaciones, págs. 20–28 y 42–53, y estrés, págs. 79–83.

[Reproducción y archivos de cálculo](../../calculo/README.md)
