# Soporte de cálculo · v1-07

[Mapa de corrección](<../entrega/edicion-v1-07/Mapa de corrección.md>) · [Plan y supuestos](../README.md) · [Controles](../ejecuciones/v1-07/)

## Repetir el cálculo y crear el ZIP

Desde la raíz del clon con Python 3.12 y rutas de salida nuevas, ejecutar los siguientes comandos. El primer programa toma las series de los Excel entregados y los parámetros del ejercicio. El segundo comprueba las respuestas guardadas y el tercero empaqueta la edición con el soporte.

```powershell
python -m pip install -r ejercicio/calculo/requirements.txt
python ejercicio/calculo/contrastar.py --salida replica
python ejercicio/calculo/verificar_entrega.py --libros ejercicio/entrega/edicion-v1-07 --ejecucion replica
python ejercicio/calculo/empaquetar.py replica Entrega_Riesgo_MEFC.zip
```

El ZIP contiene la memoria, dos plantillas, el mapa y una carpeta de cálculo con programas e instrucciones para repetir el ejercicio sin el repositorio. Los cuatro CSV se generan a partir de las series. En el repositorio se guarda únicamente la selección de sorteos y la evidencia resumida de la ejecución.

## Qué calcula cada archivo

- [resolver.py](resolver.py) construye las posiciones, los escenarios históricos, la valoración de Black–Scholes, las matrices y la búsqueda móvil. En `escenarios_historicos.csv` se conservan las filas de Series y los resultados de cada posición. En `calibracion_reciente.csv` figuran los 503 cambios diarios. En `ventanas_estres.csv` constan los tres rankings.
- [auditar.py](auditar.py) comprueba percentiles y sensibilidades a horizonte, cartera, volatilidad y correlación. [Resultados de auditoría](../ejecuciones/v1-07/auditoria.json).
- [contrastar.py](contrastar.py) recalcula el resultado histórico mediante retornos en euros, elimina cada posición por separado y compara dos formas de aplicar los shocks de tipos. Contrasta Cornish-Fisher con el cuantil del polinomio DGV y verifica las 4.443 raíces de las ventanas con otra integración. Para la revaloración completa condiciona en BBVA y su volatilidad, incorpora Telefónica con su distribución condicional y compara dos órdenes de Gauss–Hermite. [Resultados y huellas](../ejecuciones/v1-07/recalculo.json) · [Contraste](../ejecuciones/v1-07/contraste.json).
- [verificar_entrega.py](verificar_entrega.py) abre cada Excel con fórmulas y con sus valores guardados. Contrasta los veinte campos, los porcentajes, las fechas, los controles intermedios y los cuatro CSV. La opción `--referencia` admite una carpeta con libros anteriores para comparar las hojas de partida y las respuestas. El recálculo real se comprueba por separado en una aplicación de hoja de cálculo. [Conciliación](../ejecuciones/v1-07/conciliacion.json).

## Qué se puede cambiar en Excel

Al poner `Posiciones!C10` a cero, el caso 1 devuelve siete factores y un VaR de 25.499,89 €. `Sensibilidad!F10` devuelve cero al retirar por completo el corto. En el caso 2 se pueden editar el límite y los shocks de Adverso. Con cero puts en `Modelo!C9` deben coincidir al céntimo primer orden, DGV y Cornish-Fisher en `DGV!C13`, `DGV!C16` y `Calibracion!C48`. En ese caso hay que repetir las simulaciones para actualizar Monte Carlo. La hoja DGV resuelve el cuantil condicional mediante 65 puntos entre −8 y 8 y cinco pasos de Newton. Los residuos de probabilidad de ambos cálculos se ven en `DGV!C18:D18`.

La ordenación de dos millones de escenarios con PCG64 y semilla 42 se realiza en Python. Excel revalora los [16 sorteos seleccionados](../ejecuciones/v1-07/sorteos.csv) y reconstruye desde los datos la ventana con mayor VaR. `Ejecucion!C24` compara parámetros y sumas ponderadas para detectar cambios simples. Una cartera o calibración diferente exige adaptar los parámetros del código y repetir la selección. Los programas reproducen la especificación del ejercicio y no importan modificaciones de la hoja Modelo.

## Comprobar las fuentes

```powershell
python ejercicio/calculo/resolver.py --desde-repo --salida control
python ejercicio/calculo/auditar.py --ejecucion control
```

Con `--desde-repo` se comprueban las huellas SHA-256 de los dos libros vigentes. Sin esa opción se requieren los tres adjuntos de la asignatura en [resources/originales](../../resources/README.md#recuperar-los-archivos-en-otro-clon). Las dos modalidades conservan el mismo modelo.

## Regenerar la presentación

ReportLab compone el texto y MathText traza las expresiones matemáticas en formato vectorial. Matplotlib incluye las fuentes STIX utilizadas en las cinco páginas.

```powershell
python -m pip install reportlab==4.4.9 matplotlib==3.10.8
python ejercicio/calculo/memoria_entrega.py replica Memoria.pdf
```

Para reconstruir el diseño de los Excel se usan las plantillas previas a la incorporación de hojas auxiliares. Se recuperan del historial en una carpeta temporal. Solo esta operación de maquetación requiere Node 24, el módulo `@oai/artifact-tool` 2.8.263 y Python con `lxml` 6.1.1.

```powershell
git archive --format=zip -o base.zip 869a4509f64358f067d64b21c461a4ad31347fe5 ejercicio/entrega/edicion-v1-03
Expand-Archive base.zip base
node ejercicio/calculo/libros.mjs base/ejercicio/entrega/edicion-v1-03 replica intermedio
python ejercicio/calculo/acabado.py intermedio libros
python ejercicio/calculo/verificar_entrega.py --libros libros --ejecucion replica --referencia ejercicio/entrega/edicion-v1-07
```

Los identificadores internos del exportador pueden variar entre ejecuciones. La conciliación comprueba los datos, las fórmulas de respuesta y los resultados con precisión previa al redondeo.
