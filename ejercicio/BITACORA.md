# Bitácora del ejercicio

**Plan v1 · Entrega vigente v1-07.** Las cinco aclaraciones confirman los criterios aplicados. Las veinte respuestas se mantienen. [Plan](README.md) · [Mapa de corrección](<entrega/edicion-v1-07/Mapa de corrección.md>) · [Soporte](calculo/README.md)

## Aclaraciones docentes

Consulta del 12/12/2026, resuelta el 14/12/2026. La segunda columna resume las respuestas del profesorado. La tercera distingue las decisiones de cálculo y los controles de la entrega.

| Cuestión | Criterio confirmado | Aplicación en la entrega |
| --- | --- | --- |
| 1 · Danone | R. Knop confirma el corto. | Incluir −1.000.000 € de `Cartera!A5`. Retirarlo solo para medir su efecto en `Resultados!B17:D18`. |
| 1 · Bono y plazo | R. Knop confirma 1.000.000 € de valor de mercado y VaR a un día. | Descontar los flujos para deducir el nominal de 992.736,07 € en `Posiciones!F7`. Aplicar 488 movimientos conjuntos de una sesión. |
| 2 · Horizonte | A. Cortés confirma diez sesiones y admite calibrar con cambios diarios si se justifica el escalado. | Con independencia entre días y covarianza estable, sumar las covarianzas de las diez sesiones. La suma aproxima los rendimientos simples acumulados. Por el enunciado, restar diez días naturales al plazo de la put. Véanse `Modelo!E13:E14` y la página 2. |
| 2a · Primer orden | A. Cortés pide la diferencia entre ambos VaR. | Elegimos primer orden menos DGV y dividimos por el valor inicial para el porcentaje. `PlantillaResultados!C8:D8` muestra +7.435,57 € y +0,92 %. El signo y el denominador son convenciones de presentación. |
| 2c · Volatilidad BBVA | A. Cortés indica que se usen los datos tal como se suministraron. | Conservar el 10,464 % del 09/09/2022 en `Datos_ejercicio!E942`. Solo para el control en `Estres!F10`, sustituirlo por la media de los días contiguos (34,2015 %). La plantilla toma la ventana de la serie original, sin alterar ninguna observación. |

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

### 12/12/2026 · Segunda acometida v1-02

Se revisó la entrega del commit `fdf99b1` con los datos originales y tres recálculos independientes. Se mantiene la configuración provisional de v1-01. El JSON de resultados y los tres CSV se reprodujeron byte a byte. **El cambio en las veinte celdas de resultados es cero.** Las copias v1-02 de los libros y la memoria se guardan junto a la entrega anterior. [Soporte de auditoría](calculo/README.md)

| Bloque | Hallazgo y corrección frente a v1-01 |
| --- | --- |
| Caso 1 | La revaloración independiente confirmó el VaR de 29.909,72 EUR y el ES de 38.219,41 EUR. Quedan explícitas las tres lecturas de riesgo por posición. Apple tiene el mayor VaR individual de 26.804,08 EUR. Danone aporta más al VaR agregado, 14.431,40 EUR. Retirar Danone reduce el VaR en 4.409,83 EUR. El VaR de divisa es una sensibilidad aislada. |
| Horizonte y convenciones del caso 1 | La memoria identifica el índice sin fechas y la discrepancia PDF–Excel. Con nominal de 1.000.000 EUR, el VaR sería 29.914,39 EUR. Con shocks entre niveles separados por diez sesiones, 86.807,66 EUR. El percentil inclusivo daría 29.638,35 EUR. Se mantiene el caso base de una sesión y percentil exclusivo según el ejemplo docente. |
| Caso 2a y 2b | El cuantil DGV se verificó condicionando en el componente lineal e integrando entre las raíces cuadráticas. La memoria corrige la lectura del diferencial de 121,38 EUR. El intervalo de simulación al 95 % con 400.000 escenarios, 41.831,14–42.173,61 EUR, abarca el DGV. Dos millones de escenarios dan 41.972,52 EUR y 53.136,58 EUR con correlación 0,90. Ambos son controles y se conserva la muestra del plan para las cifras de entrega. |
| Escalado y exposición del caso 2 | El DGV de una sesión multiplicado por √10 daría 46.298,86 EUR. La revaloración del tiempo y gamma justifican recalcular el cuantil. Se explicita que la delta residual de BBVA equivale a 17.132,68 acciones y la vega de la cartera es de 1.571,93 EUR por punto de volatilidad. Como sensibilidad, seis incrementos de mercado con la misma reducción del plazo dan DGV de 34.106,75 EUR. |
| Caso 2c | Una segunda integración numérica verificó las 4.443 ventanas con una diferencia máxima inferior a 0,001 EUR. La ganadora supera a la segunda en solo 0,69 EUR y su VaR sin put queda a 255,10 EUR del máximo de la cartera de acciones. La imputación de 2022 deja el máximo intacto y cambia 252 ventanas en más de un céntimo, con un efecto local de hasta 6.016,51 EUR. Con 252 variaciones y 253 niveles, el máximo sería 81.194,63 EUR. Se conserva la convención del plan. |
| Caso 2d y 2e | Se compara la pérdida adversa con ambos VaR recientes y el estresado. Con las mismas caídas bursátiles, la pérdida sube a 65.495,57 EUR con volatilidad constante y a 73.830,53 EUR si la volatilidad baja diez puntos. La nota de una página mantiene el dictamen frente al límite y concreta cuándo es más débil la cobertura. |
| Excel | Se retiró de la copia del caso 1 el nombre oculto roto `SpreadsheetBuilder_2` y su vínculo externo huérfano. Ninguna fórmula lo usaba. El caso 2 abre en `PlantillaResultados`. Se reabrieron las copias y se comprobaron todas las hojas, datos, fórmulas y celdas de resultados frente a v1-01. |

**Decisiones para iterar.** Priorizar la confirmación del horizonte y el tratamiento del corto de Danone. Revisar la interpretación de la casilla de primer orden al recibir la respuesta de Alexandra. Para una validación de uso habitual, contrastar los pronósticos con P&L realizados al mismo horizonte y seguir poblaciones de estrés cercanas. Los controles de convergencia de esta acometida miden consistencia numérica y precisión de simulación.

### 12/12/2026 · Tercera acometida v1-03

Se parte del commit `0a9de23`. La búsqueda acotada al remitente de la asignatura no devolvió una respuesta a las aclaraciones. Se aplican los supuestos provisionales de cartera y horizonte y se documentan sus sensibilidades. [Soporte reproducible](calculo/README.md)

| Supuesto | Contraste | Decisión respecto a v1-02 |
| --- | --- | --- |
| Histórico, horizonte y Danone | Una sesión da 29.909,72 EUR. Diez intervalos históricos darían 86.807,66 EUR. Sin Danone, 25.499,89 EUR. El VaR con nominal del bono de 1.000.000 EUR sería 29.914,39 EUR. | Mantener una sesión, cartera del Excel y valor de mercado inicial. La hoja RVFXTI de Knop respalda VaR histórico de una sesión y el PDF remite a la cartera del Excel. Una aclaración del horizonte tiene prioridad sobre el matiz de nominal. |
| Histórico, cola | Las hojas RV y RVFX de Knop usan percentil exclusivo y media estricta de los P&L inferiores al cuantil. | Adoptar la desigualdad estricta en el soporte. Permanecen 24 escenarios de cola y ES de 38.219,41 EUR. |
| Caso 2, tamaño Monte Carlo | El intervalo al 95 % del error de simulación del VaR reciente pasa de 41.831,14–42.173,61 EUR a 41.898,62–42.055,79 EUR. Dos millones de escenarios conservan el prefijo de v1-02 y la estructura de Cholesky y revaloración completa del material de Cortés (págs. 21–24). | Adoptar dos millones. VaR reciente **41.972,52 EUR** (−31,52 EUR) y VaR con correlación 0,90 **53.136,58 EUR** (−52,55 EUR). El Excel cambia solo `C6:D6`. |
| Caso 2, horizonte de mercado y cobertura | Con seis sesiones hipotéticas y el mismo reloj de la put, el VaR MC baja a 33.967,91 EUR. Con diez sesiones y sin la put sube a 84.427,88 EUR. | Conservar diez sesiones para los factores y diez días naturales para la put hasta aclaración. Mostrar la cartera sin cobertura como contraste, sin modificar la cartera exigida. |
| Caso 2, estrés | La revaloración completa bajo la covarianza de la ventana ganadora da 85.335,12 EUR, frente a 81.239,49 EUR DGV. La imputación de 2022 no mueve el máximo. | Mantener el DGV al 99 % como cifra reglada por el enunciado y el histórico facilitado como base. Incorporar el contraste de revaloración para dimensionar el sesgo posible de aproximación en estrés. |

El VaR DGV reciente (42.125,42 EUR), el impacto de primer orden, las fechas de estrés y la pérdida adversa de 54.914,24 EUR se mantienen. El límite usa 16,79 % y deja 208.027,48 EUR de holgura. Se verificaron las huellas de entrada, la reproducción independiente del Monte Carlo de dos millones y los cambios de las dos celdas frente a v1-02. El caso 1 se conservó byte a byte. El caso 2 conserva sus hojas fuente, fórmulas, tipos y formato. La nota sigue ocupando una página.

**Limpieza.** La copia de trabajo conserva solo ejecución y entrega vigentes. v1-01 se recupera del commit `fdf99b1` y v1-02 de `0a9de23`. Los originales locales de la asignatura se conservan para reproducir los cálculos.

### 12/12/2026 · Cuarta acometida v1-04

**Objetivo y punto de partida.** Aplicar el plan v1 en el commit `e6af4686546c9dd5e3eba80a42f8ab07a98736f2`. Verificar las cifras antes de cambiar la entrega. Conservar v1-03 y la edición de lectura como referencia.

**Fuentes.** El clon no incluye el PDF del enunciado ni los dos Excel originales. Se verificaron las huellas SHA-256 de las dos copias `edicion-v1-03` y se recalculó desde sus hojas de mercado y las condiciones documentadas. La comprobación de los originales corresponde a la ejecución histórica. Esta revisión no renueva ese cotejo ni resuelve las cinco consultas pendientes. Se conservan el corto de Danone y la variante sin él, valor inicial del bono de un millón de euros, horizonte histórico de una sesión, diez sesiones de riesgo y diez días de plazo para la put, impacto firmado sobre el valor inicial y el dato de volatilidad original con su sensibilidad.

**Validación previa.** Se ejecutaron `resolver.py --desde-repo` y `auditar.py`. Se cotejaron posiciones, 488 escenarios, 503 cambios y 4.443 ventanas con v1-03. Las veinte respuestas se mantienen a la precisión de entrega. Después se añadieron los siguientes contrastes.

| Prueba | Resultado | Evidencia |
| --- | --- | --- |
| Caso 1, descuento relativo y retornos de posiciones ya convertidas a euros | Diferencia máxima inferior a 0,000001 € por posición. Los puestos 24 y 25 corresponden a las filas 233–234 y 187–188. El VaR de 29.909,72 € baja a 25.499,89 € sin el corto. | [Contraste del P&G y las dos pérdidas de corte](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/contraste.json) |
| 2a y 2b, PCG64, semilla 42, dos millones de vectores comunes | Monte Carlo reciente de 41.972,52 € y 53.136,58 € con correlación 0,90. Al integrar la revaloración completa se obtienen 41.979,82 € en la base. De los 152,90 € entre DGV y simulación, 145,60 € corresponden a la aproximación frente a la integral y 7,30 € a la diferencia entre la integral y esta muestra. | [Sorteos del cuantil y del intervalo](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/sorteos.csv) · [Contraste por integración](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/contraste.json) |
| 2c, 4.443 estimaciones por covarianza directa e integración en una malla independiente | La probabilidad del 1 % queda acotada al evaluar cada VaR con ±0,001 €. La ventana 18/02/2020–10/02/2021 conserva el máximo de 81.239,49 €, solo 0,69 € por encima de la segunda. La revaloración completa en esa ventana da 85.335,12 € por Monte Carlo. | [Resultados](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/recalculo.json) · [Sensibilidades](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/auditoria.json) |
| 2d y 2e, revaloración por posición y consumo | El P&G es −54.914,24 €. La put compensa el 56,27 % de la pérdida en acciones. El límite se aplica al VaR Monte Carlo reciente, con consumo del 16,79 % y holgura de 208.027,48 €. | [Auditoría](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/auditoria.json) · [Mapa](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/entrega/edicion-v1-04/Mapa%20de%20corrección.md) |

**Decisión.** Mantener las cifras anteriores. Publicar la [edición con fórmulas](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/tree/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/entrega/edicion-v1-04/) y sus [controles](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/tree/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/). Si la profesora aclara una convención, registrar aquí la respuesta, conservar esta edición y repetir los apartados afectados según la tabla de consultas.

### 12/12/2026 · Quinta acometida v1-05

**Punto de partida.** Plan v1, [commit 869a450](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/commit/869a4509f64358f067d64b21c461a4ad31347fe5). La lectura comparada de las plantillas, el perfil de entrega, la memoria y el mapa detectó tres dificultades. El índice solo existía fuera del PDF, las explicaciones repetían cifras ya visibles en las tablas y las ecuaciones aparecían como texto lineal.

**Decisión editorial.** Seguir el orden del enunciado y separar las cuestiones que el corrector debe distinguir. La primera página diferencia el aporte de Danone del efecto de retirarla. Las dos siguientes explican la protección de la put y cuánto riesgo queda, incluida la sensibilidad a la correlación. La cuarta separa la estimación de un cuantil estresado de la pérdida de un escenario. La última contiene la decisión para el comité.

**Resultados y alcance.** Se repitieron los cálculos con 488 escenarios, 503 cambios diarios, 4.443 ventanas y dos millones de simulaciones por modelo, semilla 42. Las veinte respuestas coinciden con v1-04. Se mantienen los VaR de 29.909,72 € en el caso 1, 41.972,52 € por Monte Carlo y 42.125,42 € por DGV en el caso 2, con 81.239,49 € en estrés. La diferencia entre el aporte de Danone y el cambio del VaR asciende a 10.021,57 € por la reordenación de las pérdidas. Las convenciones de la consulta inicial siguen vigentes. Se han verificado las series de las copias disponibles, sin acceso a los originales excluidos de Git.

**Verificación.** La conciliación con la edición anterior comprueba las tres hojas de datos, el orden, los campos requeridos y 75 controles adicionales. Se forzó el recálculo de copias sin caché en LibreOffice Calc y se compararon las 33.266 celdas con fórmula, sin discrepancias con tolerancia absoluta de 0,000001 y relativa de 1e-10. No se realizó una prueba en Microsoft Excel de escritorio. En una carpeta limpia se reprodujeron desde el ZIP los cuatro CSV, los cuatro JSON y el PDF, con coincidencia byte a byte en el entorno de prueba.

**Limpieza.** Se retiran de la rama activa las dos presentaciones de v1-03, la edición v1-04, los resultados duplicados y el generador de PDF antiguo. Los enlaces históricos llevan al commit de partida. La verificación y el empaquetado ya no requieren versiones anteriores. El procedimiento opcional para reconstruir el diseño de los Excel recupera las plantillas históricas desde Git. Se mantienen la bitácora completa, el catálogo y los criterios pendientes.

[Entrega](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/tree/711c5203f0c1bf5f5f8d83d693e9e024c3a6c4a0/ejercicio/entrega/edicion-v1-05/) · [Resultados](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/711c5203f0c1bf5f5f8d83d693e9e024c3a6c4a0/ejercicio/ejecuciones/v1-05/recalculo.json) · [Contraste](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/711c5203f0c1bf5f5f8d83d693e9e024c3a6c4a0/ejercicio/ejecuciones/v1-05/contraste.json) · [Conciliación](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/711c5203f0c1bf5f5f8d83d693e9e024c3a6c4a0/ejercicio/ejecuciones/v1-05/conciliacion.json)

### 17/12/2026 · Sexta acometida v1-06

**Punto de partida.** Plan v1, entrega v1-05, commit `711c520`. Incorporamos las respuestas del 14/12. Se mantienen los modelos, la atribución por escenarios del cuantil y las fuentes de las dos plantillas. El correo se resume por criterio sin adjuntos ni enlaces personales.

**Ejecución.** Se repitieron los 488 escenarios históricos, la calibración con 503 cambios diarios, los dos millones de simulaciones con semilla 42 y las 4.443 ventanas. Los cuatro CSV y los resultados de ambos casos coinciden con la reproducción de v1-05. Las huellas de los libros cambian por la edición de las notas y el formato.

**Resultados.** VaR histórico de 29.909,72 € con Danone. A diez sesiones, VaR de 49.560,99 € en primer orden, 42.125,42 € con gamma y 41.972,52 € por revaloración completa. El máximo de estrés sigue en 81.239,49 € entre el 18/02/2020 y el 10/02/2021.

**Verificación.** Las tres hojas de datos y las veinte respuestas coinciden con v1-05. Pasan los 75 controles adicionales. Se vaciaron las cachés de copias temporales y se recalcularon las 33.266 fórmulas en LibreOffice sin discrepancias con los resultados guardados. Se mantiene una única edición activa. La anterior queda en el historial.

[Entrega](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/tree/80c12001cae733d15e206af6503a4b6e4e509e35/ejercicio/entrega/edicion-v1-06/) · [Resultados](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/80c12001cae733d15e206af6503a4b6e4e509e35/ejercicio/ejecuciones/v1-06/recalculo.json) · [Contraste](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/80c12001cae733d15e206af6503a4b6e4e509e35/ejercicio/ejecuciones/v1-06/contraste.json) · [Conciliación](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/80c12001cae733d15e206af6503a4b6e4e509e35/ejercicio/ejecuciones/v1-06/conciliacion.json)

### 17/12/2026 · Séptima acometida v1-07

**Punto de partida.** Plan v1, entrega v1-06, commit `80c1200`. Se mantienen la cartera, los datos, los horizontes, el modelo y las veinte respuestas. Añadimos pruebas para explicar la atribución, la aplicación de shocks de tipos y la diferencia entre métodos.

**Caso 1.** En los 488 escenarios, Danone aporta 14.431,40 € a los 29.909,72 € de VaR. Al cerrar el corto cambia la ordenación y el VaR baja 4.409,83 €. El bono aporta 637,78 € y su retirada elevaría el VaR en 181,22 €. En `Sensibilidad` se repite el cálculo para las cuatro posiciones. A un año, el mayor repunte con cambios absolutos es 27,41 pb. El máximo con cocientes es 169,25 pb y procede de otra fecha, cuando el tipo histórico pasa del 0,05575 % al 0,12634 %.

**Caso 2.** Con 503 cambios diarios y la misma expansión DGV, Cornish-Fisher por asimetría da 41.978,78 € frente a 42.125,42 € por integración. Se mantiene la integración para las 4.443 ventanas y el máximo de 81.239,49 €. La revaloración completa por integración da 41.979,82 €. De los 152,90 € que separan DGV y Monte Carlo, 145,60 € corresponden a la aproximación de la opción y 7,30 € al muestreo con dos millones de sorteos y semilla 42.

**Comprobaciones.** Coinciden con v1-06 las tres hojas de datos y los veinte campos. Pasan 42 controles adicionales en el primer libro y 69 en el segundo. En copias sin caché, LibreOffice recalculó 12.382 y 24.356 fórmulas sin discrepancias. Sin Danone, el VaR baja a 25.499,89 € y su incremental se anula. Sin puts, primer orden, DGV y Cornish-Fisher coinciden al céntimo en 84.554,27 € y se activa el aviso de recalcular la simulación. Se reprodujo el ZIP en una carpeta vacía. Coinciden byte a byte la memoria, los cuatro CSV y los cuatro JSON del paquete.

[Entrega](entrega/edicion-v1-07/) · [Resultados](ejecuciones/v1-07/recalculo.json) · [Contraste](ejecuciones/v1-07/contraste.json) · [Conciliación](ejecuciones/v1-07/conciliacion.json)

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

## Bitácora de formato

### 12/12/2026 · Perfil y diagnóstico

Base de la revisión: entrega v1-03 del merge `f529e03`. Se revisaron las cuatro páginas de la memoria, las hojas de resultados de ambos Excel y las instrucciones de soporte. Se fijó un estándar de claridad, secuencia narrativa, navegación y estilo visual inspirado en BBVA. [Perfil de entrega](PERFIL-DE-ENTREGA.md)

| Estado | Elemento | Evidencia y siguiente cambio |
| --- | --- | --- |
| Revisado | Base técnica v1-03 | Dos plantillas abiertas en resultados, memoria de cuatro páginas, nota autónoma de una página y soporte reproducible. Base numérica de la edición. |
| Definido | Perfil editorial y visual | Resultado primero, explicación después y evidencia localizable. Paleta azul, jerarquía sencilla y unidad visible. |
| Propuesto | Memoria y mapa de corrección | Reordenar la página 2, identificar la ventana ganadora en el gráfico y enlazar cada apartado con celdas o soporte. |
| Propuesto | Excel y soporte | Aclarar unidades y la diferencia de primer orden, ajustar la impresión y probar el acceso al soporte desde una carpeta limpia. |
| Pendiente | Maquetación y prueba final | Aplicar el perfil a una nueva copia, comprobar PDF y Excel visualmente y conciliar las veinte respuestas con v1-03. |

Se incorporaron el perfil, el diagnóstico y el plan de cambios al repositorio. La maquetación está en estado de propuesta. Al aplicar un cambio, anotar el archivo o página, el estado, el motivo y la comprobación correspondiente.

### 12/12/2026 · Edición de lectura aplicada

Base numérica **v1-03**. Se creó una edición de entrega separada de las plantillas y la memoria usadas como referencia. [Mapa de corrección](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/entrega/edicion-v1-03/Mapa%20de%20corrección.md)

| Estado | Elemento | Cambio y comprobación |
| --- | --- | --- |
| Aplicado y revisado | Memoria | Paleta azul, Arial incrustada, una respuesta al inicio de cada página y cuatro marcadores de navegación. La diferencia de primer orden se distingue de los VaR. El gráfico señala la ventana de estrés y la nota al comité ocupa una página autónoma. Se renderizaron y revisaron las cuatro páginas. |
| Aplicado y conciliado | Dos Excel | Solo se editaron las hojas de resultados para incorporar Arial, ajustar anchos y añadir notas de moneda y primer orden. Quedaron configuradas áreas de impresión A4 a una página, con las marcas de respuesta originales. Se compararon las veinte celdas, sus tipos y sus formatos numéricos con v1-03. Las hojas fuente se conservaron byte a byte. |
| Aplicado y comprobado | Soporte | El mapa enlaza cada apartado a su página, celdas o evidencia. La guía enumera los tres originales y el orden de reproducción. En una carpeta limpia se regeneraron el JSON de resultados, la auditoría y los tres CSV, todos idénticos byte a byte a v1-03. |

El VaR histórico de **29.909,72 EUR**, el Monte Carlo reciente de **41.972,52 EUR**, el VaR estresado de **81.239,49 EUR** y los demás resultados corresponden a v1-03. [Conciliación editorial de los Excel](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-03/validacion_editorial_excel.json)

### 12/12/2026 · Edición con fórmulas y memoria de cinco páginas

| Elemento | Cambio | Prueba de aceptación |
| --- | --- | --- |
| Caso 1 | Se añaden Posiciones, Escenarios y Cuantiles. Los diez campos de la plantilla enlazan al cálculo. Los rótulos llevan al detalle y B3 permite volver. | 8.923 fórmulas. Se verificaron los 488 escenarios completos, las dos atribuciones agregadas y los diez campos de salida. Al anular el corto, el VaR baja a 25.499,89 €, el de divisa permanece en 17.506,62 € y quedan siete factores. |
| Caso 2 | Se reconstruyen valoración, griegas, covarianzas, Cholesky, cuantil condicional, revaloración de sorteos, selección de estrés, P&G adverso y consumo. Se añaden C15:C17 para 2b, 2d y 2e. Python conserva la ordenación masiva y el cálculo de las tablas de ventanas. | 24.328 fórmulas. Se cotejaron diez respuestas, las 503 filas de calibración, los 16 vectores seleccionados y las 4.443 ventanas. Con el límite en 40.000 € se muestra un exceso de 1.972,52 €. Sin aumento de volatilidad, el P&G pasa a −65.495,57 €. Al retirar las puts se desactivan los resultados sujetos a una nueva ordenación. |
| Ambos libros | Se conservan el orden inicial, el contenido de Cartera, Series y Datos_ejercicio y las marcas de respuesta. Se definen áreas A4, enlaces internos y hoja activa de resultados. | Se reabrieron las copias con y sin los valores guardados. Se borraron las cachés de fórmulas en copias de prueba y se forzó el recálculo en LibreOffice Calc. Las veinte respuestas coinciden y no hay celdas con error. Se revisó la impresión de ambas plantillas. No se probó en Microsoft Excel de escritorio. |
| Memoria | La página 1 demuestra la interpolación histórica. La 2 explica Black–Scholes y la aproximación. La 3 revalora los escenarios del percentil y separa el error de aproximación del de simulación. La 4 muestra la ventana máxima y el P&G adverso. La 5 es una nota autónoma al comité. | Cinco páginas A4 revisadas tras renderizar, cinco marcadores de navegación, texto seleccionable, fuente incrustada y referencias a las celdas por apartado. |
| Reproducción | El ZIP separa la entrega del soporte y conserva las instrucciones para trabajar sin originales ni acceso al repositorio. | Se descomprimió en una carpeta limpia. Se regeneraron los cuatro CSV, resultados, auditoría, contraste y PDF, con coincidencia byte a byte en el entorno de prueba. Se volvieron a conciliar las plantillas. |

[Conciliación y huellas de los dos libros](https://github.com/AlvaroChacarra/ejercicio-riesgo-de-mercado/blob/869a4509f64358f067d64b21c461a4ad31347fe5/ejercicio/ejecuciones/v1-04/conciliacion.json) · [Reconstrucción del paquete](calculo/README.md)

### 12/12/2026 · Lectura y navegación de v1-05

| Elemento | Cambio y comprobación |
| --- | --- |
| Memoria | Cinco páginas A4, índice con cinco destinos, marcadores y retorno al índice desde el pie. La tipografía matemática STIX conserva fracciones, potencias, símbolos y subíndices como elementos vectoriales. Se revisaron las cinco páginas renderizadas, los márgenes y las referencias. |
| Caso 1 | El resumen muestra en B18 y D18 la aportación y el efecto de reordenar escenarios. D21 comprueba que las aportaciones suman el VaR. Se mantienen las marcas y celdas de la plantilla. |
| Caso 2 | El resumen muestra el valor de partida, el VaR de primer orden, los dos rangos del percentil y el consumo del límite. El plazo y la confianza enlazan con Modelo. Se verificaron ambas áreas de impresión. |
| Soporte | El mapa enlaza preguntas y comprobaciones. Se simplificaron las instrucciones y el perfil. El paquete contiene una sola edición y los ficheros de cálculo necesarios para corregirla. |

### 17/12/2026 · Criterios confirmados en v1-06

La memoria conserva cinco páginas y la nota al comité ocupa la última. Las páginas 1, 2 y 4 distinguen la cartera de referencia, el escalado de los factores y el control del dato de 2022. Los Excel explican el signo del impacto, la base del porcentaje y las sensibilidades. Se revisaron las páginas renderizadas y las hojas de resultados. El acabado de Excel admite ahora tanto las hojas con configuración previa de impresión como las que carecen de márgenes definidos.

### 17/12/2026 · Memoria ejecutiva y lectura de los contrastes en v1-07

Las cinco páginas A4 abren con la conclusión y remiten al cálculo en el pie. La nota al comité incluye la decisión, el margen frente al límite, el riesgo residual y qué revisar antes de ampliar posiciones. El índice y los cinco marcadores permiten ir directamente a cada apartado. Las tablas usan líneas finas, las fórmulas se trazan como vectores y la tipografía STIX se distribuye con Matplotlib. Se comprobaron los enlaces y se revisaron las cinco páginas renderizadas.

El primer resumen enlaza `Sensibilidad` desde `Resultados!A19`. El segundo enlaza el contraste de cuantiles desde `PlantillaResultados!B27`. Se revisó la impresión de ambos resúmenes y los nuevos bloques. El mapa explica por qué las páginas 4 y 5 usan la misma ventana con dos métodos diferentes.
