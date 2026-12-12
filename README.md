# MEFC 2026 · Ejercicio de riesgo de mercado

El ejercicio tiene dos casos. El primero mide el riesgo por simulación histórica de una cartera con renta fija, divisa y acciones. El segundo compara VaR paramétrico y Monte Carlo en una cartera de acciones con una put, y añade pruebas de correlación, estrés y escenarios.

## Entrega vigente · v1-04

[Memoria y nota al comité](<ejercicio/entrega/edicion-v1-04/Memoria - Riesgo de mercado.pdf>) · [Excel del caso 1](<ejercicio/entrega/edicion-v1-04/Caso 1 - VaR histórico.xlsx>) · [Excel del caso 2](<ejercicio/entrega/edicion-v1-04/Caso 2 - Riesgo de mercado.xlsx>) · [Mapa de corrección](<ejercicio/entrega/edicion-v1-04/Mapa de corrección.md>)

Las veinte celdas de respuesta contienen fórmulas y coinciden con la edición auditada anterior. Los libros abren en resultados. Desde cada rótulo se puede saltar al cálculo. La memoria explica la decisión, el método y la procedencia de las cifras en el orden de los apartados.

## Dónde empezar

| Para | Abrir |
| --- | --- |
| Consultar el enunciado de noviembre de 2026 | [Catálogo y ubicación de los originales del curso](resources/README.md) |
| Localizar datos, celdas y ejemplos docentes | [Catálogo de recursos](resources/README.md) |
| Revisar la especificación de cada caso | [Plan v1 y criterios de validación](ejercicio/README.md) |
| Reproducir los resultados y la auditoría | [Soporte de cálculo](ejercicio/calculo/README.md) |
| Consultar las decisiones vigentes y seguir las iteraciones | [Bitácora](ejercicio/BITACORA.md) |
| Revisar el formato de la entrega | [Perfil de entrega](ejercicio/PERFIL-DE-ENTREGA.md) |
| Retomar el proyecto en una sesión de Codex | [Guía del repositorio](AGENTS.md) |

## Estado y alcance

El VaR histórico al 95 % a una sesión es **29.909,72 €** con Danone y **25.499,89 €** sin el corto. En el caso 2, el VaR Monte Carlo al 99 % a diez sesiones es **41.972,52 €**. El VaR delta-gamma-vega es **42.125,42 €** con la ventana reciente y **81.239,49 €** en estrés.

Se pueden recalcular los dos casos desde el clon usando las series incluidas en las plantillas. El [soporte de cálculo](ejercicio/calculo/README.md) permite generar un ZIP con las dos plantillas, la memoria, el mapa, el código y los archivos de comprobación. Se conserva la [edición v1-03](<ejercicio/entrega/edicion-v1-03/Mapa de corrección.md>) como referencia.

Los adjuntos originales se excluyen de Git. La validación v1-04 comprueba las series disponibles y los resultados bajo las [convenciones registradas](ejercicio/BITACORA.md#consulta-a-alexandra-cortés). Para verificar también los originales, sigue la [guía de recuperación](resources/README.md#recuperar-los-archivos-en-otro-clon).
