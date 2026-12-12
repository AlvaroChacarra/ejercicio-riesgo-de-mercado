# Plan de resolución

El enunciado pide dos plantillas Excel cumplimentadas, archivos de cálculo de soporte y una memoria concisa con supuestos, fórmulas o algoritmos, resultados y conclusiones. La nota del caso 2e tiene un máximo de una página. Las convenciones propuestas aquí se registrarán en el soporte al resolver cada caso. [Enunciado, págs. 1–2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf)

En ambos casos, usar `P&L = valor del escenario − valor inicial` y expresar el VaR como cuantil de la pérdida `−P&L`.

## Caso 1 · Simulación histórica al 95%

### Cartera y convenciones

- El PDF enumera un bono bullet de cinco años con cupón anual del 3% y valor de 1.000.000 EUR, un largo de 1.078.300 USD y acciones de Apple por 1.078.300 USD. La hoja `Cartera` añade en `A5` un corto de Danone por 1.000.000 EUR. Usar la hoja como caso principal, dado que el PDF remite a ella, y generar una comparación con las tres posiciones listadas en el PDF. [Plantilla del caso 1, `Cartera!A2:A5`](../resources/originales/VaR_Varios-AFI.xlsx)
- Adoptar un horizonte de una observación diaria por escenario, dado el índice de días de `Series` y la ausencia de otro horizonte en este caso. Aplicar los 488 cambios consecutivos y equiponderados al estado inicial, manteniendo juntos los shocks de cada fila. Registrar el horizonte en la memoria. [Plantilla del caso 1, `Series!A2:I493`](../resources/originales/VaR_Varios-AFI.xlsx)
- Usar diferencias absolutas entre TCC históricos tras dividirlos por 100. Para EURUSD, Apple y Danone, multiplicar el nivel inicial por el cociente entre niveles históricos consecutivos. EURUSD se expresa en USD por EUR, así que los importes en USD se dividen por la cotización. Descontar los flujos anuales del bono con la curva cupón cero por vencimiento. Como convención de partida, interpretar el millón de euros como valor inicial y ajustar el nominal para reconciliarlo con ese valor. Fijar y documentar la capitalización al implementar el cálculo.

### Qué calcular y dónde entregarlo

| Celdas en `Resultados` | Salida | Método de trabajo |
| --- | --- | --- |
| `B1` | Número de factores | Contar cinco nodos de tipos, EURUSD, Apple y Danone cuando forme parte de la cartera. |
| `B2`, `B4:B6` | VaR, EaR, ratio EaR/VaR y Expected Shortfall | Agregar P&L en EUR por escenario. `VaR = −q₀,₀₅(P&L)`, `EaR = q₀,₉₅(P&L)` y Expected Shortfall igual a la pérdida media de la peor cola del 5%. Documentar interpolación y tratamiento del borde de la cola. |
| `B3` | VaR por tipo de cambio | Reaplicar únicamente los shocks de EURUSD y revalorar tanto el saldo USD como el contravalor de Apple. |
| `B7:B8`, `C7:C8` | Activos de mayor y menor riesgo y aportaciones | Ordenarlos por su VaR individual como convención de partida. Para la aportación al VaR total, usar las pérdidas de cada activo en los escenarios del cuantil agregado, con los mismos pesos de interpolación. Comprobar que todas las aportaciones sumen el VaR y explicar si alguna cubre riesgo. |

Validar los valores iniciales, la suma del P&L por posición, la conversión FX, la dirección del P&L del bono al subir los tipos y del corto al subir Danone, y que el Expected Shortfall sea al menos tan grande como el VaR en magnitud de pérdida. Las referencias docentes definen EaR en la cola de ganancias y distinguen la aportación al VaR de la variación del VaR al quitar un activo. [Knop, págs. 10–16 y 29–37](../resources/docencia/roberto-knop/VAR_AGE_MEFC.pdf) · [Cortés, págs. 64–68](../resources/docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf)

## Caso 2 · VaR al 99% y horizonte de 10 días

La cartera a 15/05/2026 tiene 50.000 acciones de Telefónica, 30.000 acciones de BBVA y 30.000 puts europeas ATM largas sobre BBVA. La put tiene plazo inicial de seis meses, dividendo cero y tipo libre de riesgo continuo del 3%. Tomar `C4` para el strike ATM y `E4` para la volatilidad inicial. Plantear un multiplicador de una acción por opción como supuesto explícito. Usar Black–Scholes para valorar la put y comprobar la valoración inicial antes de modelar shocks. [Enunciado, pág. 1](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf) · [Datos del caso 2, `Datos_ejercicio!B4:E4`](<../resources/originales/MEFC Datos ejercicios riesgo mercado 2026.xlsx>)

### 2a · Calibración, aproximación y revaloración completa

1. Ordenar las últimas 504 observaciones y calcular 503 vectores conjuntos. Usar rendimientos relativos simples de BBVA y Telefónica y diferencias absolutas de volatilidad implícita en decimales. Estimar la covarianza muestral de los tres factores y fijar las medias del modelo en cero.
2. Construir shocks normales a 10 días. Como hipótesis de partida, usar `Σ₁₀ = 10 × Σ₁` para los factores bajo independencia temporal. Aplicar `10/365` años de reducción de plazo en la put y documentar cómo se expresa el plazo inicial de seis meses. El escalado propuesto se aplica a la covarianza de los factores. La distribución de P&L refleja gamma, vega y el paso del tiempo, por lo que hay que calcular su cuantil al horizonte objetivo.
3. En el paramétrico, sumar el P&L lineal de las acciones al de la put con `delta × ΔS + ½ × gamma × (ΔS)² + vega × Δσ`, multiplicado por el número de opciones. Incorporar el efecto temporal con theta de calendario a 10 días y contrastarlo con el cambio de precio a spot y volatilidad constantes. Para obtener el percentil, condicionar por el shock de BBVA. El P&L restante es lineal en los dos factores normales condicionales. Integrar la CDF condicional e invertirla en el 1% de P&L. Comprobar el resultado contra una simulación del mismo polinomio y contra el cuantil normal cuando se anula gamma.
4. En Monte Carlo, usar la misma calibración y generar shocks correlacionados con semilla fija. Aplicar a cada precio `S₀ × (1 + r)` y a la volatilidad `σ₀ + Δσ`. Revalorar acciones y put con el plazo reducido escenario a escenario. Como criterio de partida para volatilidades no positivas, usar un suelo positivo explícito, registrar cuántos escenarios activa y medir si afecta al cuantil. Verificar estabilidad del VaR al aumentar el número de simulaciones.
5. Comparar ambos VaR en EUR y en porcentaje del valor inicial total. Para `C8:D8`, proponer `VaR de primer orden − VaR delta-gamma-vega`, manteniendo delta, vega y theta y suprimiendo gamma. Mostrar también ambos VaR en el soporte. Explicar las diferencias por exposición y por aproximación de la opción.

Las notas de Monte Carlo y delta-gamma aportan la construcción de normales correlacionadas, el contraste de la aproximación contra revaloración y la forma de la distribución con gamma. [Cortés, págs. 20–28 y 42–53](../resources/docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf)

### 2b · Correlación de Telefónica y BBVA a 0,90

Sustituir el par simétrico en la matriz de correlación y verificar simetría, diagonal unitaria y autovalores. Con el histórico reciente y las transformaciones anteriores, `ρ(BBVA, Telefónica) ≈ 0,15755`, `ρ(BBVA, Δσ) ≈ −0,42611` y `ρ(Telefónica, Δσ) ≈ −0,17630`. Al sustituir el primer coeficiente por 0,90, el autovalor mínimo es aproximadamente `0,06279`. Conservar las otras correlaciones y las volatilidades marginales. Repetir el chequeo usando la matriz de precisión completa antes de simular. [Datos del caso 2, `Datos_ejercicio!B4:E507`](<../resources/originales/MEFC Datos ejercicios riesgo mercado 2026.xlsx>)

Construir la nueva covarianza con las mismas desviaciones típicas. Comparar los dos VaR Monte Carlo usando los mismos sorteos independientes y las mismas reglas de valoración. Si cambian los datos y la matriz deja de ser viable, ajustar lo mínimo los dos pares restantes con una restricción de semidefinición positiva, fijando 0,90 y la diagonal. Documentar la matriz anterior y posterior junto con la prueba de validez. [Referencia metodológica](../resources/README.md#consultas-metodológicas-complementarias)

### 2c · Ventana histórica adversa

Evaluar las ventanas móviles de 252 sesiones consecutivas observadas, usando las 251 variaciones internas si se adopta esa convención. Puntuar cada ventana por el VaR paramétrico a 10 días del apartado 2a, calibrado con esa ventana y con las posiciones y sensibilidades fijadas al 15/05/2026. Guardar la tabla de ventanas, el criterio de desempate y las fechas de la de mayor VaR. Comparar ese valor con el reciente. Repetir la clasificación para la cartera de acciones y comprobar cuánto cambia el orden de las ventanas al quitar la put. [Enunciado, pág. 2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf) · [Cortés, págs. 79–83](../resources/docencia/alexandra-cortes/Afi_MEFC_RiesgoMercado_2026.pdf)

### 2d · Escenario adverso

Revalorar las tres posiciones con Telefónica `−12%`, BBVA `−18%`, volatilidad implícita `+0,10` en decimal y diez días naturales menos de plazo. Mostrar P&L por posición, P&L neto y comparación en euros con el VaR al 99%. Explicar cómo la caída de BBVA y el aumento de volatilidad afectan a la cobertura y por qué la magnitud de un escenario adverso puede superar un cuantil. [Enunciado, pág. 2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf)

### 2e · Nota para el comité

En una página, recomendar el método de uso habitual y sus controles, resumir las limitaciones que importen para esta cartera y explicar qué condiciones agravan las pérdidas. Comparar el VaR habitual en euros con 250.000 EUR y fundamentar la decisión con el VaR reciente, su sensibilidad, el VaR estresado y el P&L adverso. Identificar con claridad el indicador al que se aplica el límite. [Enunciado, pág. 2](../resources/originales/Afi_MEFC_EjercicioRiesgoMercado_2026.pdf)

### Mapa a plantilla y soporte

| Elemento | Destino |
| --- | --- |
| 2a, VaR reciente y efecto del primer orden | `PlantillaResultados!C5:D6` y `C8:D8`. Procedimiento del percentil, griegas y comparación en el soporte. |
| 2b, correlación 0,90 | Soporte y memoria con matrices, resultado y comparación. |
| 2c, VaR estresado y fechas | `PlantillaResultados!C11:D12`. Tabla de ventanas y comparación sin put en el soporte. |
| 2d, revaloración adversa | Soporte y memoria con P&L por posición y comparación con el VaR. |
| 2e, decisión frente al límite | Nota al comité, de una página como máximo. |

## Secuencia de trabajo y revisión

1. Cerrar y registrar las convenciones de cartera, unidades, signos y horizonte. Confirmar que las fuentes coinciden con el [catálogo](../resources/README.md).
2. Implementar los cálculos de cada caso con soporte reproducible. Guardar los escenarios históricos del caso 1 y, para el caso 2, guardar calibraciones, semilla, número de simulaciones, validación de la opción, métricas y ventanas.
3. Rellenar dos copias de las plantillas y verificar celdas, porcentajes y fechas al reabrirlas. Comprobar que la put larga tiene delta negativa y gamma y vega positivas en la fecha base. Comparar griegas con diferencias finitas y reconciliar la suma de P&L en el escenario adverso.
4. Redactar la memoria y la nota con las cifras verificadas del soporte. Revisar la entrega contra los dos casos y los cinco apartados de la segunda parte.
