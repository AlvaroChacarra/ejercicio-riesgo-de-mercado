# MEFC 2026 · Riesgo de mercado

[Memoria y nota al comité](<ejercicio/entrega/edicion-v1-07/Memoria - Riesgo de mercado.pdf>) · [Excel 1](<ejercicio/entrega/edicion-v1-07/Caso 1 - VaR histórico.xlsx>) · [Excel 2](<ejercicio/entrega/edicion-v1-07/Caso 2 - Riesgo de mercado.xlsx>) · [Mapa de corrección](<ejercicio/entrega/edicion-v1-07/Mapa de corrección.md>)

La entrega **v1-07** estudia dos carteras. Cerrar el corto de Danone reduciría el VaR de la primera en **4.409,83 €**. En la segunda, las puts de BBVA reducen el VaR un **50,29 %**. Proponemos mantener la cobertura y vigilar la exposición a Telefónica. El VaR consume el **16,79 %** del límite de 250.000 €.

| Medida | Horizonte | VaR |
| --- | --- | ---: |
| Simulación histórica con Danone | 1 sesión · 95 % | 29.909,72 € |
| Monte Carlo con put | 10 sesiones · 99 % | 41.972,52 € |
| Delta-gamma-vega con put | 10 sesiones · 99 % | 42.125,42 € |
| Delta-gamma-vega en estrés | 10 sesiones · 99 % | 81.239,49 € |

## Verificación

Las veinte respuestas de las plantillas contienen fórmulas. El [soporte de cálculo](ejercicio/calculo/README.md) permite recalcular los casos desde el clon, [conciliar las respuestas](ejercicio/ejecuciones/v1-07/conciliacion.json) y crear el ZIP de entrega. El índice de la memoria y los enlaces de los Excel permiten recorrer la solución sin ejecutar código.

El [plan](ejercicio/README.md) explica los métodos. La [bitácora](ejercicio/BITACORA.md) documenta las [aclaraciones docentes del 14 de diciembre](ejercicio/BITACORA.md#aclaraciones-docentes), las convenciones del modelo y las pruebas realizadas. Los adjuntos originales del curso están excluidos de Git. El [catálogo](resources/README.md) documenta cómo recuperarlos para contrastar sus huellas.

[Perfil de entrega](ejercicio/PERFIL-DE-ENTREGA.md) · [Guía del repositorio](AGENTS.md)
