# Perfil de entrega para corrección

## Aplicación en v1-04

El [mapa de corrección](<entrega/edicion-v1-04/Mapa de corrección.md>) recoge la edición vigente. El caso 2a ocupa dos páginas para separar la valoración y el cuantil paramétrico de la revaloración por Monte Carlo. El apartado 2b acompaña a esta última. El estrés y el escenario están en la página 4, y la nota autónoma al comité en la 5. Las plantillas mantienen las hojas de partida, el orden y las veinte celdas de respuesta. Los enlaces de los rótulos abren los cálculos que justifican las cifras.

El diagnóstico de v1-03 y las propuestas iniciales se conservan debajo como antecedente. [Comprobaciones de v1-04](BITACORA.md#bitácora-de-formato)

## Estándar de entrega

La entrega permite encontrar la respuesta, entender qué la explica y comprobar de dónde sale. El corrector puede recorrerla en el orden del enunciado y saltar directamente al apartado que esté revisando. La lectura funciona tanto en pantalla como en A4.

| Momento de lectura | Qué debe encontrar el corrector |
| --- | --- |
| Primera mirada | Qué se ha resuelto, qué documentos abrir y dónde está cada caso. Un índice pequeño en la primera página o en un archivo de entrada basta. |
| Lectura de la memoria | En cada apartado, primero el resultado, después lo que lo explica y por último el método o supuesto que determina la respuesta. |
| Comprobación | La hoja y celda, la unidad y el archivo de soporte. Cada cifra relevante tiene un camino corto hasta sus datos y cálculo. |

### Identidad visual

Tomar de BBVA la claridad de la presentación y la jerarquía del azul. Para el trabajo MEFC, propongo una paleta propia con azul profundo `#004481` para títulos y encabezados, azul medio `#1464A5` para llamadas y series principales, azul muy claro `#EAF4FB` para fondos de apoyo y gris tinta `#23364A` para texto. El blanco es el fondo dominante. [Referencia pública de BBVA](https://www.bbva.com/es/innovacion/bbva-estrena-una-nueva-identidad-de-marca-mas-optimista-y-empatica/)

- Usar una sans serif legible, como Aptos o Arial, con dos pesos y cifras tabulares donde estén disponibles. Incrustar la fuente del PDF cuando sea posible. Cuerpo de 11 puntos como objetivo y tablas legibles al 100 %. Una sola familia por pieza.
- Componer en una columna, con márgenes cómodos, títulos que indiquen el apartado y espacio entre bloques. Usar azul claro con texto oscuro para llamadas. Los signos y las etiquetas también deben comunicar el significado al imprimir en gris.
- Alinear las cifras por la derecha y declarar la unidad una vez por columna. Mostrar EUR con formato español y dos decimales en tablas de comprobación. Redondear el texto y mantener la precisión almacenada. Identificar las pérdidas de escenarios con P&G firmado y distinguir porcentajes de puntos porcentuales.
- Conservar la estructura, el orden y las marcas de respuesta de las plantillas docentes. Aplicar los azules y la tipografía propuesta en la memoria, en la guía de soporte y en los elementos añadidos a la entrega.

### Recorrido de la memoria

| Página orientativa | Pregunta que responde | Qué debe quedar claro |
| --- | --- | --- |
| 1 · Caso 1 | ¿Qué cambia al incluir Danone? | VaR con y sin Danone, motivo de la decisión provisional y diferencia entre VaR individual, aportación y efecto de retirar una posición. |
| 2 · Caso 2a–2b | ¿Cuánto riesgo hay y qué aporta la cobertura? | Comparación de métodos, impacto de primer orden, exposición neta de BBVA, efecto de la correlación y alcance del intervalo de simulación. |
| 3 · Caso 2c–2d | ¿Qué ocurre bajo estrés? | Ventana elegida, fragilidad de su primer puesto, pérdida del escenario adverso y contribución de la put. El gráfico sitúa la ventana en el histórico. |
| 4 · Caso 2e | ¿Qué decisión tomaría el comité? | Una página autónoma con la recomendación, el VaR habitual frente al límite, la holgura y las situaciones que ameritan revisar la posición. |

Fijar junto a cada resultado la fecha de valoración, la confianza y el horizonte pertinentes. En el caso 2, distinguir las diez sesiones de riesgo de los diez días naturales que se restan al plazo de la put. Diferenciar la ventana de estimación, la ventana de estrés y el escenario hipotético.

Ejemplo de voz para la nota. **El VaR habitual es de 41.972,52 €, el 16,79 % del límite. La pérdida del escenario adverso asciende a 54.914,24 €. Con estos resultados, mantendríamos la cartera y seguiríamos de cerca la cobertura.**

## Valoración de v1-03

La base técnica está bien resuelta. Los dos Excel están cumplimentados, los supuestos provisionales están trazados y la memoria ya tiene cuatro páginas, tablas coherentes, un gráfico que aporta contexto y una nota al comité de una página. La secuencia de casos funciona y las cifras principales se pueden reproducir. [Memoria de referencia v1-03](<entrega/v1-03/Memoria - Riesgo de mercado.pdf>) · [Soporte de cálculo](calculo/README.md)

La principal mejora es de lectura y navegación. En la página 2 se concentran valoración, calibración, dos metodologías, correlación y varias sensibilidades en bloques similares. El encabezado «VaR o diferencia» mezcla métricas que tienen interpretaciones distintas. En la página 3, el gráfico deja al lector la tarea de identificar el máximo y distinguirlo de los periodos cercanos. Las fuentes y rangos están documentados, pero la memoria todavía no ofrece una ruta directa de cada apartado a su celda o archivo de respaldo.

Los dos libros respetan sus formatos docentes y abren en resultados. La hoja del caso 1 muestra cifras con dos decimales y sin símbolo de moneda. En el caso 2, la leyenda de color describe qué rellenar y el rótulo de primer orden deja por explicar qué representa el importe firmado. Los resultados y los datos de las plantillas son la referencia para una edición visual acotada.

## Cambios propuestos por prioridad

1. **Dar al corrector un mapa de corrección.** Una entrada de una pantalla con el orden recomendado y un índice por apartado. Incluir el caso 1 con `Resultados!B1:B8` y `C7:C8`, el 2a con `PlantillaResultados!C5:D6` y `C8:D8`, y el 2c con `C11:D12`. Para 2b, 2d y 2e, señalar la página y el soporte correspondiente.
2. **Reeditar las cuatro páginas alrededor de una conclusión por bloque.** Abrir cada página con el dato que responde al enunciado. En la segunda, separar visualmente los VaR de la diferencia de primer orden, explicar qué aporta la put y dejar el intervalo de Monte Carlo como control de precisión. Conservar en la memoria las fórmulas o el algoritmo esenciales y enlazar los contrastes y pruebas de detalle en el soporte. Señalar la ventana seleccionada en el gráfico y anotar que aventaja a la segunda por 0,69 €.
3. **Afinar los Excel sin rediseñar las plantillas.** Mostrar unidades en un rótulo de apoyo, explicitar qué significa `C8:D8` cerca de la tabla y comprobar anchos, legibilidad y áreas de impresión. Conservar la hoja activa de resultados, las celdas que pide el ejercicio y la precisión numérica. Usar una nota breve de alcance si el formato de la plantilla permite incorporarla con claridad.
4. **Preparar la entrega para que otra persona pueda abrirla y reproducirla.** Usar nombres que identifiquen los dos casos y la memoria. Poner el comando de reproducción, las dependencias y el orden de lectura de los CSV al inicio de la guía de soporte. Indicar que el script necesita los adjuntos originales bajo sus nombres exactos y dónde colocarlos. Probar ese recorrido desde una carpeta limpia con los adjuntos del curso.
5. **Cerrar con una revisión humana.** Abrir los dos Excel y recorrer las cuatro páginas al 100 % y en vista de impresión. Conciliar las veinte celdas con v1-03, comprobar signos, fechas y unidades, y verificar que cada pregunta del enunciado se localiza por su número. La nota debe caber en una página y poder leerse por sí sola.

El objetivo de esta revisión es editorial y de presentación. La siguiente versión debe conservar los resultados auditados de v1-03 mientras se aplican los cambios de formato. [Decisiones y estado de la edición](BITACORA.md#bitácora-de-formato)
