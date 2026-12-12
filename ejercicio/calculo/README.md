# Soporte de cálculo

## Reproducir v1-04 desde el repositorio

El [mapa de corrección](<../entrega/edicion-v1-04/Mapa de corrección.md>) enlaza los dos libros y la memoria. Los cálculos se pueden repetir con un clon limpio. Los comandos se ejecutan desde la raíz en una carpeta de salida nueva. Se probaron en Python 3.12 con las versiones de [requirements.txt](requirements.txt).

```powershell
python -m pip install -r ejercicio/calculo/requirements.txt
python ejercicio/calculo/contrastar.py --libros ejercicio/entrega/edicion-v1-04 --salida replica
python ejercicio/calculo/verificar_entrega.py --libros ejercicio/entrega/edicion-v1-04 --ejecucion replica --referencia ejercicio/entrega/edicion-v1-03
python ejercicio/calculo/empaquetar.py replica Entrega_Riesgo_MEFC.zip
```

El ZIP contiene únicamente la entrega vigente y una carpeta `Calculo` con los programas, las instrucciones para trabajar sin el repositorio, cuatro CSV y cuatro JSON. Para abrir las plantillas no se necesita Python. Para comprobar los cálculos no hace falta volver a maquetar los archivos. El empaquetador exige un nombre de salida libre y verifica que los libros se corresponden con la ejecución.

### De los datos a las respuestas

1. [resolver.py](resolver.py) usa las filas de `Series`, las condiciones de `Cartera` y los niveles de `Datos_ejercicio`. Las posiciones y las convenciones del enunciado se codifican según el [plan v1](../README.md). [contrastar.py](contrastar.py) llama a ambos casos sin tomar resultados de las plantillas, repite el cálculo histórico con otra expresión del P&G y comprueba el cuantil de las 4.443 ventanas mediante integración independiente.
2. En la plantilla 1, `Posiciones`, `Escenarios` y `Cuantiles` realizan todo el cálculo. La conversión de los tipos históricos a tanto por uno se aplica exclusivamente a los cambios. La columna R de Escenarios mantiene Apple en USD a su precio actual para aislar divisa. Los aportes promedian posibles empates y deben sumar el VaR sin redondear.
3. En la plantilla 2, `Modelo`, `Cambios` y `Calibracion` construyen la valoración y la covarianza. `DGV` condiciona en el retorno estandarizado de BBVA, integra sobre 65 puntos de −8 a 8 con paso 0,25 y aproxima el percentil del 1 % con cinco pasos de Newton. `C18:D18` muestra el residuo de probabilidad. El motor Python usa integración adaptativa para la referencia y el contraste de la búsqueda móvil.
4. NumPy genera dos millones de vectores por semilla 42 y conserva los prefijos de 200.000 y 400.000. Se aplica Cholesky a los mismos vectores en cada calibración. Python ordena por P&G ascendente y exporta los 16 registros necesarios en [sorteos.csv](../ejecuciones/v1-04/sorteos.csv). Excel obtiene los shocks, revalora los activos y calcula el percentil y los límites del intervalo por rangos. El control de integración condiciona en BBVA y su volatilidad, incorpora Telefónica por su probabilidad condicional y contrasta dos órdenes de Gauss–Hermite.
5. Python calcula las tres series de VaR de `Ventanas!D9:F4451`. Excel enlaza las fechas con el histórico, selecciona el máximo y reconstruye su covarianza y su VaR. `Estres!C21` debe ser cero al céntimo. `Ejecucion` compara parámetros y sumas de niveles ponderadas por el índice para detectar cambios. Si hay desvíos, la plantilla deja de publicar los resultados que dependen de la ordenación previa. Las sumas ayudan a detectar ediciones sencillas. La integridad de los archivos se contrasta por separado mediante SHA-256.
6. [verificar_entrega.py](verificar_entrega.py) reabre cada libro con y sin los valores guardados. Contrasta las veinte fórmulas de la plantilla, los importes, fechas, signos, porcentajes y las cuatro tablas CSV. Con `--referencia` también coteja el orden y el contenido de las hojas fuente y las respuestas previas. La tolerancia monetaria general es 0,000001 € antes de redondear. Leer los valores almacenados no ejecuta las fórmulas. La [bitácora](../BITACORA.md#bitácora-de-formato) documenta la prueba de recálculo en hoja de cálculo.

El código está parametrizado para la cartera prescrita. Cambiar solo el límite o los shocks adversos actualiza el Excel directamente. Una cartera, calibración o semilla distintas obligan a revisar los parámetros de los programas y volver a generar los rangos y el barrido. Repetir los comandos con otra cifra escrita en `Modelo` no importa esa modificación.

### Evidencia de v1-04

[Resultados y huellas](../ejecuciones/v1-04/recalculo.json) · [Auditoría y alternativas](../ejecuciones/v1-04/auditoria.json) · [Control por integración](../ejecuciones/v1-04/contraste.json) · [Conciliación de libros](../ejecuciones/v1-04/conciliacion.json)

Los CSV de escenarios, calibración y ventanas se generan en `replica` y se entregan en el ZIP. Los de v1-03 se conservan para comparar ejecuciones. Los dos millones de P&G por modelo se reproducen con la semilla y el código, sin almacenar las simulaciones completas en Excel.

### Reconstrucción opcional de la presentación

La memoria usa ReportLab 4.4.9 y Lato Regular y Bold. Se pueden colocar `Lato-Regular.ttf` y `Lato-Bold.ttf` en la carpeta de trabajo. El generador comprueba que cada página cabe en A4 y que los caracteres existen en la fuente.

```powershell
python -m pip install reportlab==4.4.9
python ejercicio/calculo/memoria_entrega.py replica Memoria.pdf
```

Para reconstruir únicamente el diseño de los Excel se usaron Node 24, `@oai/artifact-tool` 2.8.242 y Python con `lxml` 6.1.1. Esta etapa de edición requiere un entorno con ese módulo de Node ya disponible. Los dos libros finales están incluidos. [libros.mjs](libros.mjs) añade las fórmulas a las copias de v1-03. [acabado.py](acabado.py) configura los enlaces, la impresión y la hoja activa en el XML. Para cotejar una nueva exportación, usar una carpeta diferente.

```powershell
node ejercicio/calculo/libros.mjs ejercicio/entrega/edicion-v1-03 replica intermedio
python ejercicio/calculo/acabado.py intermedio libros
python ejercicio/calculo/verificar_entrega.py --libros libros --ejecucion replica --referencia ejercicio/entrega/edicion-v1-03
```

### Contraste con la edición previa y con los originales

Para repetir la ejecución principal con las copias históricas del repositorio y verificar sus huellas, ejecutar los dos comandos siguientes. Para usar los adjuntos de la asignatura, omitir `--desde-repo`. El segundo comando valida el mismo conjunto de fuentes que utilizó el primero.

```powershell
python ejercicio/calculo/resolver.py --desde-repo --salida control
python ejercicio/calculo/auditar.py --ejecucion control
```

## Procedimiento histórico de v1-03 con los adjuntos originales

1. Reúne los tres adjuntos del curso y colócalos en `resources/originales/` con estos nombres exactos. El programa comprueba sus huellas SHA-256. [Recuperación y huellas](../../resources/README.md#recuperar-los-archivos-en-otro-clon)

   - `Afi_MEFC_EjercicioRiesgoMercado_2026.pdf`
   - `VaR_Varios-AFI.xlsx`
   - `MEFC Datos ejercicios riesgo mercado 2026.xlsx`

2. Desde la raíz del repositorio, con Python 3.13, NumPy 2.2.6, SciPy 1.17.1 y openpyxl 3.1.5, ejecuta los comandos de abajo. Usa una carpeta de salida nueva.

```powershell
python ejercicio/calculo/resolver.py --escenarios 2000000 --salida ejercicio/ejecuciones/v1-03-reproduccion
python ejercicio/calculo/auditar.py --ejecucion ejercicio/ejecuciones/v1-03-reproduccion
```

[resolver.py](resolver.py) reproduce la ejecución principal y [auditar.py](auditar.py) calcula los contrastes. Monte Carlo usa semilla 42 y dos millones de escenarios. Las variantes base y de correlación comparten sorteos.

La memoria se reconstruye con Python y ReportLab, usando los resultados y el archivo de auditoría. [generar_memoria.py](generar_memoria.py)

```powershell
python ejercicio/calculo/generar_memoria.py ejercicio/ejecuciones/v1-03-reproduccion "Memoria - reproduccion.pdf"
```

## Evidencia archivada de v1-03

| Archivo | Contenido |
| --- | --- |
| [Resultados y configuración](../ejecuciones/v1-03/resultados.json) | Métricas de ambos casos, carteras, griegas, matrices, controles y huellas de las fuentes. |
| [Escenarios históricos](../ejecuciones/v1-03/escenarios_historicos.csv) | 488 escenarios con filas de origen, shocks aplicados y P&L por posición, la variante sin Danone y la sensibilidad aislada a la divisa. |
| [Calibración reciente](../ejecuciones/v1-03/calibracion_reciente.csv) | 503 variaciones conjuntas con fechas, rendimientos simples y cambios absolutos de volatilidad en decimal. |
| [Ventanas de estrés](../ejecuciones/v1-03/ventanas_estres.csv) | 4.443 ventanas ordenadas con put, con acciones y con la sensibilidad al dato de 2022. |
| [Auditoría numérica](../ejecuciones/v1-03/auditoria.json) | Revaloración independiente, intervalos del cuantil y sensibilidades a horizonte, cobertura y modelo de estrés. |
| [Conciliación de Excel](../ejecuciones/v1-03/revision_excel.json) | Comparación con v1-02 y valores de las dos celdas que cambian. |
| [Control de la edición](../ejecuciones/v1-03/validacion_editorial_excel.json) | Veinte respuestas cotejadas con v1-03, notas añadidas y áreas de impresión. |

Los CSV usan punto decimal y punto y coma como separador de campos. Para abrirlos en Excel con configuración española, selecciona esos parámetros al importar.

Los archivos de v1-01 y v1-02 se conservan en los commits `fdf99b1` y `0a9de23`. Para recuperar una versión completa fuera de la carpeta de trabajo, usa `git archive --format=zip -o v1-02.zip 0a9de23`.
