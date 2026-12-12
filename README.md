# MEFC 2026 · Ejercicio de riesgo de mercado

El ejercicio tiene dos casos. El primero mide el riesgo por simulación histórica de una cartera con renta fija, divisa y acciones. El segundo compara VaR paramétrico y Monte Carlo en una cartera de acciones con una put, y añade pruebas de correlación, estrés y escenarios.

## Dónde empezar

| Para | Abrir |
| --- | --- |
| Leer qué se pide y qué hay que entregar | [Enunciado de noviembre de 2026](resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf) |
| Localizar datos, celdas y ejemplos docentes | [Catálogo de recursos](resources/README.md) |
| Pasar del enunciado al cálculo | [Plan y criterios de validación](ejercicio/README.md) |
| Retomar el proyecto en una sesión de Codex | [Guía del repositorio](AGENTS.md) |

## Estado y alcance

La fase de preparación deja los originales verificados, los materiales docentes organizados y las decisiones metodológicas identificadas. Queda por implementar los cálculos, rellenar las dos plantillas y redactar la memoria. La nota al comité pertenece al caso 2 y tiene un máximo de una página.

Dos comprobaciones sirven de punto de partida. En el caso 1, el Excel incluye un corto de Danone que el PDF omite en su lista. En el caso 2, el cambio de correlación Telefónica–BBVA a 0,90 conserva una matriz definida positiva con los datos recientes de la plantilla. El plan explica cómo incorporar ambos hallazgos. [Plan de resolución](ejercicio/README.md)

Los PDF, Excel y Word suministrados están disponibles en esta copia local. Git registra las guías y el plan. Si se parte de otro clon, el catálogo indica cómo recuperar los archivos desde los adjuntos originales. [Organización y recuperación de fuentes](resources/README.md#recuperar-los-archivos-en-otro-clon)
