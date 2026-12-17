# Plan de ejecución · v1

La [entrega v1-07](<entrega/edicion-v1-07/Mapa de corrección.md>) aplica este plan con dos plantillas Excel enlazadas, [cálculos reproducibles](calculo/README.md) y una memoria con supuestos, algoritmos, resultados y conclusiones. Las [comprobaciones de los dos libros](ejecuciones/v1-07/conciliacion.json) cubren los veinte campos y los datos de soporte. La nota del caso 2e tiene un máximo de una página. [Enunciado, págs. 1–2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf)

## Secuencia de cálculo

1. Abrir la [bitácora](BITACORA.md#aclaraciones-docentes) y aplicar las aclaraciones del 14/12/2026 y las convenciones indicadas para cada caso. Registrar la versión del plan, el commit y las huellas SHA-256 de los tres originales utilizados. [Catálogo y huellas](../resources/README.md#recuperar-los-archivos-en-otro-clon)
2. Leer ambos Excel con tipos de dato y conservar los originales. Verificar los rangos del catálogo y los tamaños esperados de las muestras antes de calcular. Los 489 niveles del caso 1 producen 488 shocks diarios. En el caso 2, las 504 fechas recientes producen 503 shocks y las 4.694 fechas del histórico completo permiten 4.443 ventanas de 252 sesiones.
3. Implementar primero el caso 1. Para el caso 2, implementar una sola valoración de la cartera y de la put, y reutilizarla en 2a, 2b y 2d. Calibrar 2c con el mismo método paramétrico que 2a. Consultar las [dependencias y los comandos de reproducción](calculo/README.md).

En ambos casos, usar `P&L = valor del escenario − valor inicial` y expresar el VaR como cuantil de la pérdida `−P&L`. Mantener precisión en el cálculo y redondear al presentar. Para los percentiles empíricos, usar la interpolación de `PERCENTILE.EXC` de Excel, como en los ejemplos docentes. [Ejemplo `RVFX` de Knop](../resources/docencia/roberto-knop/VaR_Varios231026.xlsm)

## Caso 1 · Simulación histórica al 95%

### Cartera y convenciones

1. Valorar en euros el bono bullet de cinco años con cupón anual del 3%, el efectivo de 1.078.300 USD y las acciones de Apple por 1.078.300 USD. Añadir el corto de Danone de 1.000.000 EUR al caso base. Deducir las unidades de acciones de sus valores iniciales y mantenerlas fijas, incluido el signo del corto. [Plantilla del caso 1, `Cartera!A2:A5`](../resources/originales/VaR_Varios-AFI.xlsx)
2. Descontar los cupones y el principal con los cinco tipos cupón cero de `Series!B2:F2`, aplicando `flujoₖ / (1 + TCCₖ)ᵏ`. Fijar el nominal que da un valor inicial de 1.000.000 EUR y usar ese mismo nominal en todos los escenarios. Convertir las dos exposiciones en USD a EUR dividiendo por EURUSD.
3. Construir 488 escenarios equiponderados de una sesión y aplicar los shocks conjuntos a `Series!B2:I2`. En tipos, dividir primero los niveles históricos por 100 y aplicar las diferencias absolutas. Para EURUSD y acciones, multiplicar el nivel inicial por el cociente entre niveles históricos consecutivos. Mantener el calendario de flujos del bono fijo en los escenarios de mercado. [Plantilla del caso 1, `Series!A2:I493`](../resources/originales/VaR_Varios-AFI.xlsx)
4. Calcular el P&L de cada posición y su suma. Repetir las métricas agregadas y la atribución para la variante de tres posiciones usando los mismos shocks y excluyendo el P&L de Danone. Registrar las diferencias en el soporte. [Decisión sobre Danone](BITACORA.md#aclaraciones-docentes)

**Retirada de posiciones.** En `Sensibilidad!B6:H10`, restar al VaR actual el VaR de la cartera sin cada activo. El efectivo de la operación no se reinvierte. Cada retirada exige ordenar de nuevo las 488 pérdidas. Las aportaciones usan los escenarios de corte de la cartera original y suman su VaR. Los incrementales pueden cambiar de signo y no tienen por qué sumar el VaR.

**Tipos.** En `Sensibilidad!B15:H17` se compara la mayor subida simulada del tipo a un año con shocks absolutos y relativos. Buscar cada máximo por separado. El cociente entre dos tipos históricos amplifica variaciones pequeñas cuando el denominador se aproxima a cero.

### Qué calcular y dónde entregarlo

| Celdas en `Resultados` | Salida | Método de trabajo |
| --- | --- | --- |
| `B1` | Número de factores | Ocho en el caso base y siete en la variante. Cada nodo de tipos cuenta como un factor. |
| `B2`, `B4:B6` | VaR, EaR, ratio EaR/VaR y Expected Shortfall | `VaR = −q₀,₀₅(P&L)` y `EaR = q₀,₉₅(P&L)`. Registrar el ratio como cociente, dejando constancia si el VaR es cero. Para el Expected Shortfall, promediar las pérdidas con P&L estrictamente inferior a `q₀,₀₅`, como en la hoja RVFX de Knop, y guardar el número de escenarios de cola. |
| `B3` | VaR por tipo de cambio | Reaplicar únicamente los shocks de EURUSD y revalorar tanto el saldo USD como el contravalor de Apple. |
| `B7:B8`, `C7:C8` | Activos de mayor y menor riesgo y aportaciones | Ordenar las posiciones por su VaR individual. Para la aportación en EUR, usar la pérdida de cada posición en los escenarios que delimitan el cuantil de la cartera, con los mismos pesos de interpolación del percentil. Si hay empate en el P&L agregado de alguno de esos niveles, usar la aportación media de los escenarios empatados. |

**Control antes de rellenar.** Reconciliar los valores iniciales y comprobar que el P&L del bono y del corto cae cuando suben los tipos y Danone, respectivamente. Confirmar que el componente FX incluye las dos exposiciones en USD, que el Expected Shortfall es al menos tan grande como el VaR y que las aportaciones suman el VaR agregado en EUR. [Knop, págs. 10–16 y 29–37](../resources/docencia/roberto-knop/VAR_AGE_MEFC.pdf) · [Cortés, págs. 64–68](../resources/docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf)

## Caso 2 · VaR al 99% y horizonte de 10 sesiones

La cartera a 15/05/2026 tiene 50.000 acciones de Telefónica, 30.000 acciones de BBVA y 30.000 puts europeas ATM largas sobre BBVA. Usar una acción por opción, strike igual al spot inicial de BBVA, dividendo cero y tipo libre de riesgo continuo del 3%. Valorar con Black–Scholes usando `T₀ = 0,5` y `T₁ = 0,5 − 10/365`. El valor inicial `V₀` incluye las acciones y la put. [Enunciado, pág. 1](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf) · [Datos del caso 2, `Datos_ejercicio!B4:E4`](<../resources/originales/MEFC Datos ejercicios riesgo mercado 2026.xlsx>)

### 2a · Calibración, aproximación y revaloración completa

1. Ordenar las 504 fechas recientes y calcular los 503 vectores de shocks en el orden fijo `(r_BBVA, r_Telefónica, Δσ)`. Usar rendimientos relativos simples de las acciones y cambios absolutos de volatilidad en decimal. Estimar covarianza muestral con denominador `n − 1`. Suponer vectores diarios normales de media cero, independientes entre sesiones y con covarianza constante en cada ventana. Sumar los cambios de volatilidad y aproximar los rendimientos simples acumulados por la suma de los diarios, omitiendo los productos cruzados de la capitalización. Las covarianzas entre sesiones se anulan, de modo que `Σ₁₀ = 10 × Σ₁`. Las desviaciones típicas se multiplican por `√10` y las correlaciones se conservan. Calcular el cuantil con la distribución a diez sesiones porque la convexidad de la put y el paso del tiempo impiden aplicar directamente la regla de la raíz al VaR diario.
2. **Paramétrico.** Sumar el P&L de las acciones al de las 30.000 puts aproximado por `delta × ΔS + ½ × gamma × (ΔS)² + vega × Δσ`, con griegas iniciales. Añadir un término temporal fijo por put `P(S₀, σ₀, T₁) − P(S₀, σ₀, T₀)`. Informar de ese término por separado para explicar el efecto del tiempo.
3. **Cuantil paramétrico.** Escribir el P&L como `c + a·b + g·b² + Y`, donde `b` es el shock de rendimiento de BBVA y `Y` es la suma lineal de los shocks de Telefónica y de volatilidad. Condicionado a `b`, `Y` es normal con media `Cov(Y,b)·b/Var(b)` y varianza `Var(Y) − Cov(Y,b)²/Var(b)`. Integrar la CDF condicional sobre la normal de `b` y resolver `F(q) = 0,01`. El VaR es `−q`. Contrastar el cuantil con una simulación del mismo polinomio y con la fórmula normal al anular gamma. Para acelerar la búsqueda móvil se pueden reutilizar nodos y pesos de Gauss–Hermite y contrastar las primeras ventanas con mayor precisión.
4. **Monte Carlo.** Generar normales independientes con semilla `42` y conservar sus prefijos de 200.000 y 400.000 como controles. Desde v1-03, usar dos millones de escenarios para la cifra de entrega. Transformar los shocks por Cholesky con la covarianza del horizonte, aplicar `S₀ × (1 + r)` y `σ₀ + Δσ`, y revalorar por completo con `T₁`. Sustituir las volatilidades no positivas por `0,0001` en decimal. Si un spot simulado llega a cero o menos, valorarlo en cero y usar el límite de Black–Scholes para la put si es BBVA. Registrar los casos tratados y la estabilidad del cuantil. La deriva cero corresponde a los factores antes de ese tratamiento.
5. **Comparación.** Expresar ambos VaR en EUR y como fracción de `V₀`. Calcular aparte el VaR de primer orden anulando gamma, con los mismos delta, vega y efecto temporal. Calcular `C8 = VaR de primer orden − VaR DGV` y `D8 = C8 / V₀` según la [convención de impacto](BITACORA.md#aclaraciones-docentes) y guardar ambos VaR en el soporte. Explicar la contribución de la opción, la diferencia entre aproximación y revaloración completa y por qué el escalado se aplica a la covarianza de los factores.

**Control antes de comparar.** Reconciliar `V₀` por posición. Verificar delta negativa y gamma y vega positivas para la put inicial y contrastarlas con diferencias finitas. Comprobar que los shocks simulados reproducen aproximadamente las medias y covarianzas del modelo. Si el salto de 200.000 a 400.000 simulaciones afecta a la interpretación, aumentar la muestra y registrar la convergencia.

Las notas de Monte Carlo y delta-gamma aportan la construcción de normales correlacionadas, el contraste de la aproximación contra revaloración y la forma de la distribución con gamma. [Cortés, págs. 20–28 y 42–53](../resources/docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf)

**Control de Cornish-Fisher.** En `Calibracion!B42:H54` se usa el mismo polinomio DGV de la integración. Sea `L` la parte lineal, `x` el rendimiento de BBVA y `c + L + g·x²` el resultado. Con `v = Var(x)`, `d = Cov(L,x)` y normalidad conjunta centrada, la media es `μ = c + g·v`, la varianza `s² = Var(L) + 2(g·v)²` y el tercer momento central `m₃ = 6g·d² + 8(g·v)³`. Para el cuantil normal del 1 % `z`, la corrección por asimetría da `z* = z + (z² − 1)·m₃/(6s³)` y `VaR ≈ −μ − s·z*`. Comparar la aproximación con la integración condicional en el periodo reciente y en la ventana que maximiza el DGV. La plantilla usa la integración.

### 2b · Correlación de Telefónica y BBVA a 0,90

Sustituir el par simétrico en la matriz de correlación y verificar simetría, diagonal unitaria y autovalores. Con el histórico reciente y las transformaciones anteriores, `ρ(BBVA, Telefónica) ≈ 0,15755`, `ρ(BBVA, Δσ) ≈ −0,42611` y `ρ(Telefónica, Δσ) ≈ −0,17630`. Al sustituir el primer coeficiente por 0,90, el autovalor mínimo es aproximadamente `0,06279`. Conservar las otras correlaciones y las volatilidades marginales. Repetir el chequeo usando la matriz de precisión completa antes de simular. [Datos del caso 2, `Datos_ejercicio!B4:E507`](<../resources/originales/MEFC Datos ejercicios riesgo mercado 2026.xlsx>)

Construir la nueva covarianza con las mismas desviaciones típicas. Comparar los dos VaR Monte Carlo usando los mismos sorteos independientes y las mismas reglas de valoración. Si cambian los datos y la matriz deja de ser viable, ajustar lo mínimo los dos pares restantes con una restricción de semidefinición positiva, fijando 0,90 y la diagonal. Guardar matriz base, matriz del escenario y autovalores. [Referencia metodológica](../resources/README.md#consultas-metodológicas-complementarias)

### 2c · Ventana histórica adversa

1. Evaluar las 4.443 ventanas móviles de 252 sesiones con sus 251 variaciones internas. Puntuar cada ventana por el VaR delta-gamma-vega al 99% y 10 sesiones de 2a. Recalibrar su covarianza y mantener fijas las posiciones y sensibilidades de 15/05/2026. Elegir el mayor VaR usando precisión de cálculo completa y la fecha inicial más antigua en caso de empate.
2. Guardar las fechas, el VaR y el orden de todas las ventanas. Comparar el VaR de la ganadora con el reciente. Volver a ordenar las ventanas con la cartera de solo acciones y mostrar la posición de la ventana ganadora anterior y la mejor ventana para las acciones.
3. Usar la serie original, incluido el 10,464 % del 09/09/2022, para la plantilla y la memoria. Solo como [control de sensibilidad](BITACORA.md#aclaraciones-docentes), repetir la búsqueda con la media de las dos fechas contiguas y comparar el máximo y sus fechas. [Enunciado, pág. 2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf) · [Cortés, págs. 79–83](../resources/docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf)

### 2d · Escenario adverso

Revalorar las tres posiciones con Telefónica `−12%`, BBVA `−18%`, volatilidad implícita `+0,10` en decimal y diez días naturales menos de plazo. Mostrar P&L por posición, P&L neto y comparación en euros con el VaR al 99%. Explicar cómo la caída de BBVA y el aumento de volatilidad afectan a la cobertura y por qué la magnitud de un escenario adverso puede superar un cuantil. [Enunciado, pág. 2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf)

### 2e · Nota para el comité

En una página, recomendar el método de uso habitual y sus controles, resumir las limitaciones que importen para esta cartera y explicar qué condiciones agravan las pérdidas. Comparar el VaR habitual en euros con 250.000 EUR y fundamentar la decisión con el VaR reciente, su sensibilidad, el VaR estresado y el P&L adverso. Identificar con claridad el indicador al que se aplica el límite. [Enunciado, pág. 2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf)

### Mapa a plantilla y soporte

| Elemento | Destino |
| --- | --- |
| 2a, VaR reciente y efecto del primer orden | `PlantillaResultados!C5:D6` y `C8:D8`. Procedimiento del percentil, griegas y comparación en el soporte. |
| 2b, correlación 0,90 | `PlantillaResultados!C15`, `Calibracion!F19:H21` y `MonteCarlo!C24`. Memoria, pág. 3. |
| 2c, VaR estresado y fechas | `PlantillaResultados!C11:D12`. Tabla de ventanas y comparación sin put en el soporte. |
| 2d, revaloración adversa | `PlantillaResultados!C16` y `Adverso!C15:F17`. P&G por posición y comparación con el VaR en la pág. 4. |
| 2e, decisión frente al límite | `PlantillaResultados!C17` y `Adverso!C24:G24`. Nota al comité en la pág. 5. |

## Cierre de la acometida

1. Guardar el cálculo y sus instrucciones de reproducción bajo `ejercicio/`. Conservar por ejecución la configuración, las métricas y los archivos necesarios para reconstruir los resultados. El caso 1 requiere los escenarios y la atribución en cada cartera. El caso 2 requiere calibraciones, matrices, griegas, semilla, tamaños de muestra, P&L adverso y tablas de ventanas. Las simulaciones aleatorias se pueden reproducir a partir de la semilla sin guardar todos los sorteos.
2. Rellenar **copias** de las plantillas. Reabrirlas y conciliar las diez celdas del caso 1 y los rangos `C5:D6`, `C8:D8` y `C11:D12` del caso 2 con el soporte. Verificar que se mantienen las hojas de datos, que los porcentajes son fracciones con formato de porcentaje y que las fechas de la ventana son fechas de Excel.
3. Generar la memoria y la nota con las cifras de la misma ejecución. Revisar la conciliación del P&L adverso por posición, la cobertura de 2a–2e, la comparación de VaR con el límite de 250.000 EUR y la extensión de una página de la nota.
4. Añadir el resultado de la ejecución y sus referencias a la [bitácora](BITACORA.md#registro-de-acometidas). Si hay una aclaración posterior, registrar el cambio y repetir desde el primer cálculo afectado, conservando disponibles las cifras de la ejecución anterior.
