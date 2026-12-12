# MEFC 2026 · Riesgo de mercado

[Memoria y nota al comité](<ejercicio/entrega/edicion-v1-05/Memoria - Riesgo de mercado.pdf>) · [Excel 1](<ejercicio/entrega/edicion-v1-05/Caso 1 - VaR histórico.xlsx>) · [Excel 2](<ejercicio/entrega/edicion-v1-05/Caso 2 - Riesgo de mercado.xlsx>) · [Mapa de corrección](<ejercicio/entrega/edicion-v1-05/Mapa de corrección.md>)

La entrega **v1-05** estudia dos carteras. La primera mide cuánto riesgo añade el corto de Danone. La segunda compara el riesgo con y sin una put de BBVA, contrasta dos métodos de VaR y evalúa si la cartera cumple el límite.

| Medida | Horizonte | VaR |
| --- | --- | ---: |
| Simulación histórica con Danone | 1 sesión · 95 % | 29.909,72 € |
| Monte Carlo con put | 10 sesiones · 99 % | 41.972,52 € |
| Delta-gamma-vega con put | 10 sesiones · 99 % | 42.125,42 € |
| Delta-gamma-vega en estrés | 10 sesiones · 99 % | 81.239,49 € |

## Verificación

Las veinte respuestas de las plantillas contienen fórmulas. El [soporte de cálculo](ejercicio/calculo/README.md) permite recalcular los casos desde el clon, [conciliar las respuestas](ejercicio/ejecuciones/v1-05/conciliacion.json) y crear el ZIP de entrega. El índice de la memoria y los enlaces de los Excel permiten recorrer la solución sin ejecutar código.

El [plan](ejercicio/README.md) recoge los métodos y la [bitácora](ejercicio/BITACORA.md) distingue decisiones provisionales y pruebas realizadas. Los adjuntos originales del curso están excluidos de Git. El [catálogo](resources/README.md) documenta cómo recuperarlos para contrastar sus huellas.

[Perfil de entrega](ejercicio/PERFIL-DE-ENTREGA.md) · [Guía del repositorio](AGENTS.md)
