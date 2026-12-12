# Mapa de corrección

**MEFC 2026 · Riesgo de mercado**

Edición de lectura. Base de cálculo **v1-03**.

Abre la [memoria con nota al comité](<Memoria - Riesgo de mercado.pdf>) para seguir el enunciado. Las dos plantillas abren en resultados. [Excel del caso 1](<Caso 1 - VaR histórico.xlsx>) · [Excel del caso 2](<Caso 2 - Riesgo de mercado.xlsx>)

| Apartado | Memoria | Excel | Comprobación |
| --- | --- | --- | --- |
| **1. Simulación histórica** | Pág. 1 · Cartera, con y sin Danone | Excel 1 · `Resultados!B1:B8` y `C7:C8` | [488 escenarios y P&G por posición](../../ejecuciones/v1-03/escenarios_historicos.csv) |
| **2a. VaR reciente y primer orden** | Pág. 2 · Efecto de la put y control de simulación | Excel 2 · `PlantillaResultados!C5:D6` y `C8:D8` | [503 shocks de calibración](../../ejecuciones/v1-03/calibracion_reciente.csv) y [resultados del caso 2](../../ejecuciones/v1-03/resultados.json) |
| **2b. Correlación 0,90** | Pág. 2 · Sensibilidad a la correlación | — | [Matriz y VaR del escenario 0,90](../../ejecuciones/v1-03/resultados.json) |
| **2c. VaR estresado** | Pág. 3 · Ventana marcada en el gráfico | Excel 2 · `PlantillaResultados!C11:D12` | [Ranking de 4.443 ventanas y contraste sin put](../../ejecuciones/v1-03/ventanas_estres.csv) |
| **2d. Escenario adverso** | Pág. 3 · P&G por posición | — | [Revaloración con distintos shocks de volatilidad](../../ejecuciones/v1-03/auditoria.json) |
| **2e. Decisión ante el límite** | Pág. 4 · Nota al comité, una página | — | [VaR habitual, límite y holgura](../../ejecuciones/v1-03/resultados.json) |

Para recalcular, sigue la [guía de soporte](../../calculo/README.md) con los tres adjuntos originales del curso.
