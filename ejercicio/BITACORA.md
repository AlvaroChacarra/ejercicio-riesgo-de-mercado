# Bitácora del ejercicio

Plan vigente: **v1**. La siguiente acometida aplicará las decisiones de abajo a los dos casos y producirá una primera resolución reproducible. [Plan de ejecución](README.md)

## Consulta a Alexandra Cortés

**12/12/2026.** El usuario confirmó que envió el correo. La respuesta está pendiente. Las decisiones de la tabla son aplicables desde la primera ejecución. Cuando llegue la respuesta, anotar aquí la fecha, la aclaración y los cálculos que cambia.

| Pregunta enviada | Decisión provisional y fundamento | Qué revisar si cambia |
| --- | --- | --- |
| ¿Se incluye el corto de Danone? | **Sí, en el caso base.** El PDF remite a `Cartera`, `A5` muestra el corto de 1.000.000 EUR y `Series` contiene su histórico. Ejecutar también la variante con las tres posiciones del PDF mediante las mismas filas históricas. | Si Alexandra excluye Danone, promover esa variante a caso principal y actualizar número de factores, métricas agregadas y atribución. |
| ¿El millón del bono es nominal o valor de mercado? ¿Cuál es el horizonte histórico? | **Valor de mercado inicial de 1.000.000 EUR y una sesión por escenario.** El PDF usa «valor», así que se deduce el nominal de la curva inicial con capitalización anual. El Excel indexa días y el ejemplo docente más próximo usa un día. | Si el millón es nominal, actualizar flujos y P&L del bono. Si cambia el horizonte, reconstruir los shocks históricos conjuntos. Recalcular el caso 1 desde el bloque afectado, incluidas sus dos variantes. |
| ¿Diez sesiones para los factores y diez días naturales para la put? | **Diez sesiones de mercado para la covarianza y diez días naturales de reducción del plazo.** Se usa una covarianza diaria común multiplicada por diez bajo independencia temporal. El vencimiento inicial es `0,5` años y el residual `0,5 − 10/365`. | Si cambia el número de sesiones, recalcular 2a, 2b y 2c, así como sus comparaciones en 2d y 2e. El escenario de 2d conserva los diez días naturales prescritos para su revaloración. |
| ¿Qué va en «Impacto aproximación primer orden»? | **La diferencia firmada `VaR de primer orden − VaR delta-gamma-vega`.** Se retira gamma y se mantienen delta, vega y el efecto temporal. `C8` lleva la diferencia en EUR y `D8` esa diferencia sobre el valor inicial total. Conservar ambos VaR en el soporte. | Si pide el VaR de primer orden o un porcentaje relativo al VaR de referencia, cambiar la salida con las cifras ya calculadas. |
| ¿Se usa el `10,464 %` de volatilidad implícita de BBVA del 09/09/2022? | **Sí, el original es el caso base.** En `Datos_ejercicio!E941:E943` figuran `34,987 %`, `10,464 %` y `33,416 %` al ordenar del 08/09 al 12/09. Para medir la influencia del punto, ejecutar 2c otra vez en una copia de cálculo sustituyéndolo por la media de sus dos vecinos, `34,2015 %`. Esa imputación es un escenario de sensibilidad. | Si confirma el valor, mantener la ejecución principal. Si facilita un valor corregido, usarlo en una nueva ejecución de 2c y actualizar la comparación, la plantilla y la nota. La observación de 2022 queda fuera de las 504 fechas de calibración reciente. |

## Versiones del plan

### v0 · Inventario y método de partida

Commit `607badb`. Identificó las fuentes, las celdas que cubrir, la discrepancia de Danone y los métodos de trabajo. El original se puede consultar desde la raíz con `git show 607badb:ejercicio/README.md`.

### v1 · 12/12/2026 · Resolución lista para ejecutar

| Área | Cambio sobre v0 |
| --- | --- |
| Supuestos y consulta | Las cinco preguntas enviadas tienen una decisión vigente, una justificación y un alcance de recálculo. |
| Caso 1 | Se fijan capitalización anual, interpolación de percentil del ejemplo docente, cola del Expected Shortfall y aportación por escenarios del cuantil. Se hace ejecutable la comparación de cartera con y sin Danone. |
| Caso 2a y 2b | Se fija la valoración base de la opción, el plazo residual y el cálculo condicional del percentil. El efecto temporal puro se calcula a precio y volatilidad constantes. En v0 se planteaba aproximarlo con theta. Se concretan el tratamiento de niveles simulados inválidos, la semilla y el control de estabilidad. |
| Caso 2c | Se fija la búsqueda en las 4.443 ventanas de 252 sesiones, el desempate y el contraste del dato de volatilidad con copia de cálculo. La cartera de solo acciones tiene su propio ranking. |
| Validación y entrega | Se definen el orden de ejecución, los controles de cada bloque y la relación de resultados con la plantilla, el soporte y la memoria. |

## Registro de acometidas

**12/12/2026 · Preparación con plan v1.** Se verificaron las huellas de los originales, los tamaños de las muestras y ventanas, el dato de volatilidad de 2022 y la validez de la matriz con correlación 0,90. El método del percentil reprodujo el cuantil normal al anular gamma y, con gamma en un caso sintético, delimitó una cola del 1,031 % en 400.000 simulaciones, compatible con el 1 % objetivo. La primera ejecución de los dos ejercicios queda pendiente.

### 12/12/2026 · Primera acometida v1-01

Se ejecutó el plan v1 del commit `468408e` con los supuestos provisionales. La aclaración de Alexandra sigue pendiente. Se verificaron las tres huellas de entrada y se registraron las versiones de las dependencias, la semilla 42 y las muestras Monte Carlo de 200.000 y 400.000 escenarios. [Soporte y reproducción](calculo/README.md)

| Bloque | Resultado de la primera ejecución |
| --- | --- |
| Caso 1, cartera con Danone | VaR al 95 % de **29.909,72 EUR**, VaR de divisa de 17.506,62 EUR, EaR de 32.051,11 EUR, ratio 1,0716 y Expected Shortfall de 38.219,41 EUR. Apple y bono son los extremos por VaR individual. |
| Caso 1, sin Danone | VaR de **25.499,89 EUR**. El corto incrementa el VaR en 4.409,83 EUR al comparar las carteras. Su aportación en el cuantil de la cartera con Danone es de 14.431,40 EUR. |
| 2a, riesgo reciente | Delta-gamma-vega de **42.125,42 EUR** y Monte Carlo de **42.004,04 EUR**. Primer orden de 49.560,99 EUR. Impacto firmado de 7.435,57 EUR, el 0,92 % de `V₀`. |
| 2b, correlación 0,90 | Monte Carlo de **53.189,13 EUR**. Sube 11.185,09 EUR, un 26,63 %, conservando las demás correlaciones y las volatilidades marginales. |
| 2c, estrés | **81.239,49 EUR** en la ventana 18/02/2020–10/02/2021. La imputación del dato de volatilidad de 2022 conserva la ventana y el máximo. Para solo acciones, el máximo es 194.251,61 EUR entre 21/02/2020 y 15/02/2021. La ventana ganadora con put queda tercera para solo acciones. |
| 2d, escenario adverso | P&L de **−54.914,24 EUR**. BBVA aporta −101.925,00 EUR, Telefónica −23.664,00 EUR y la put +70.674,76 EUR. |
| 2e, decisión | Mantener la cartera con el VaR Monte Carlo como métrica habitual. Utiliza el 16,80 % del límite de 250.000 EUR y deja 207.995,96 EUR de holgura. |

**Comprobaciones.** Los P&L del bono y del corto responden en la dirección esperada. Las aportaciones suman el VaR agregado en las dos carteras y el Expected Shortfall supera al VaR. Las griegas coinciden con diferencias finitas. El cuantil paramétrico coincide con el normal cuando gamma es cero y la cola empírica del polinomio es del 1,0035 %. El autovalor mínimo del escenario 0,90 es 0,06279. Las medias simuladas son compatibles con cero y el desvío máximo de covarianza estandarizada queda por debajo de 0,003 en ambos escenarios. Ningún spot ni volatilidad simulados requieren sustitución. Al ampliar la muestra, el VaR varía −97,99 EUR en base y −240,85 EUR en correlación 0,90. Se contrastaron 96 y 192 nodos para las 4.443 ventanas y se verificaron las diez candidatas principales con integración adaptativa. La diferencia entre los dos primeros VaR estresados es de 0,69 EUR.

**Conciliación de entrega.** Se reabrieron las dos plantillas y se verificaron las veinte celdas, las dos fechas, los porcentajes y la conservación de las hojas de datos. Una segunda ejecución reprodujo byte a byte el JSON y los tres CSV. La memoria tiene cuatro páginas y la nota del comité ocupa la última. [Resultados y evidencia](calculo/README.md)

**Siguiente iteración.** Aplicar una eventual aclaración desde el primer cálculo afectado, con v1-01 como referencia. Las sensibilidades de Danone y de volatilidad ya permiten comparar dos de las decisiones sin alterar los originales.

Al cerrar cada acometida, añadir una entrada debajo y conservar las anteriores. Si cambia un supuesto o una fuente, indicar qué caso, celdas y conclusiones se ven afectados. Guardar evidencia suficiente para comparar con la ejecución previa. Los valores publicados en las plantillas, la memoria y la nota deben proceder de la misma ejecución elegida.

```markdown
### AAAA-MM-DD · Objetivo de la acometida

- Plan y commit de partida
- Fuente o supuesto cambiado y su motivo
- Configuración de la ejecución y ubicación de los archivos de soporte
- Resultados clave y diferencias frente a la ejecución anterior
- Controles superados, desvíos y comprobaciones pendientes
- Decisión para la siguiente acometida y entregables afectados
```
