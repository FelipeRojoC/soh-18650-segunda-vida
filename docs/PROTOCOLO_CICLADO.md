# Protocolo de ciclado aplicable a cicladores de baterías

Borrador del 16 de noviembre de 2026. Actividad 10 de la carta Gantt e hito H5. Alimenta la sección 6.5 del
informe y el Anexo correspondiente.

Está escrito contra el ciclador Neware del laboratorio, usando su archivo de exportación real
(`CicladorUCN.xlsx`), pero sirve para cualquier ciclador que entregue las mismas magnitudes.

## 1. Para qué sirve

Este trabajo entrena con seis repositorios públicos. Para que una celda ensayada en el laboratorio pueda
pasar por el mismo pipeline y recibir una estimación de SoH y un tramo, el ensayo tiene que producir las
mismas variables, con la misma definición y con la calidad suficiente.

Este protocolo dice **qué configurar antes de apretar el botón**, porque hay decisiones que no se pueden
arreglar después. Si el ciclador no graba la fase de voltaje constante, esa información no existe y no se
recupera con ningún procesamiento.

## 2. Configuración mínima del ciclador

Lo que hay que dejar fijado en la pestaña de información del ensayo, antes de empezar.

| Parámetro | Valor requerido | Por qué | Dónde se ve |
|---|---|---|---|
| **Capacidad nominal** | La de la celda, en Ah | Sin ella no hay tasa C ni SoH comparable. En el archivo de ejemplo está vacía | Hoja `test`, campo `Nominal capacity` |
| **Condiciones de registro** | 10 s o 10 mV o 50 mA, lo que ocurra primero | El archivo de ejemplo trae `0s/0V/0A`, que graba solo en los cambios de paso. Con eso no se puede calcular ninguna pendiente de voltaje | Hoja `test`, campo `Record settings` |
| **Rango de voltaje** | 5 V | Suficiente para 18650 de las dos químicas | Hoja `test`, `Voltage range` |
| **Rango de corriente** | ±12 A con escala de 1 A | La escala chica da mejor resolución a C/2 en una celda de 2 a 3,5 Ah | Hoja `test`, `Current range` |
| **Canal de temperatura** | Activado, sonda en la superficie de la celda | Es una de las variables de entrada del modelo. El export de ejemplo no trae columna de temperatura en la hoja `record` | Hoja `unit`, canal `Temperature` |
| **Nombre del ensayo** | Química, temperatura, tasa y réplica | Así se recupera el metadato sin depender de una planilla aparte | Hoja `test`, `Remarks` |

## 3. El plan de pasos

Cada ciclo tiene que incluir una carga en dos etapas y una descarga completa.

| Paso | Tipo | Condición | Corte | Para qué |
|---|---|---|---|---|
| 1 | Reposo | 30 min | sin corte | Estabiliza la temperatura antes de medir |
| 2 | `CC Chg` | C/2 | Hasta el voltaje máximo de la química | Fase de corriente constante |
| 3 | `CV Chg` | Voltaje máximo | Hasta C/20 | **Fase de voltaje constante, obligatoria** |
| 4 | Reposo | 10 min | sin corte | Separa carga de descarga |
| 5 | `CC DChg` | C/2 | Hasta el voltaje mínimo de la química | Capacidad de descarga, de aquí sale el SoH |
| 6 | Reposo | 10 min | sin corte | Cierra el ciclo |

**Los pasos 2 y 3 son los que más pesan, y los dos son de carga.** Cinco de las nueve variables de entrada
salen de la carga y ninguna de ellas se puede recuperar después si el ensayo no las registró.

Del paso 2, la fase de corriente constante, salen las dos pendientes de voltaje contra tiempo, la media y la
máxima. Son las variables que más informan en la mayoría de los tramos de las dos químicas, así que ese paso
necesita el registro fino de la sección 2, cada 10 segundos o cada 10 mV. Con el registro en cero, que graba
solo en los cambios de paso, esas dos variables no existen.

Del paso 3, la fase de voltaje constante, salen la duración de la fase CV, la razón CV y la fracción de carga
en fase CV. La razón CV es la que manda en el tramo de 70 a 75 % del LFP. La fuente NMC que no registró esta
fase quedó con un modelo de seis variables en vez de nueve.

Una advertencia de interpretación. Estas variables se miden en la carga, pero el estado de salud se calcula
con la capacidad de la descarga. No hay contradicción, la carga informa sobre el estado de la celda porque
una celda envejecida se llena antes, y por eso su voltaje sube más rápido y su fase de voltaje constante se
alarga.

Los voltajes de corte dependen de la química y los define el laboratorio. En este trabajo quedaron como
dato pendiente del investigador, no se inventan.

## 4. Las pruebas de referencia, y cómo marcarlas

Si el ensayo se hace a descarga parcial, para imitar un uso real, el SoH no se puede calcular con los ciclos
parciales. Hace falta intercalar una prueba de referencia de descarga completa.

**Cada 50 ciclos, una prueba de referencia** con el plan de pasos de la sección 3, a C/2 y descarga completa.

**Hay que marcarla en el `Step Name`**, por ejemplo `RPT`. Esto no es un detalle de orden. En este trabajo,
dos de los seis repositorios intercalan ciclos parciales con pruebas de referencia sin marcarlas, y hubo que
separarlas adivinando por la forma de la distribución de capacidades. En Ampère-Lyon se logró, en las 19
celdas de descarga parcial de Sandia no, y esas celdas quedaron fuera del contraste. Marcar el paso cuesta
diez segundos y evita perder el ensayo completo.

## 5. De qué hoja sale cada variable del modelo

El export del Neware trae las hojas `unit`, `test`, `cycle`, `step`, `record`, `log`, `idle` y `curve`. Las
que importan son tres.

| Variable del modelo | Hoja | Cómo se calcula |
|---|---|---|
| **Voltaje medio de descarga** | `record` | Promedio de `Voltage(V)` sobre las muestras del paso `CC DChg` |
| **Voltaje mínimo** | `record` | Mínimo de `Voltage(V)` dentro del mismo paso |
| **Pendiente dV/dt media** | `record` | Promedio de la derivada del voltaje contra el tiempo durante el paso `CC Chg`, la fase de corriente constante de la **carga**, no de la descarga |
| **Pendiente dV/dt máxima** | `record` | Máximo de esa misma derivada, sin valor absoluto, que es el punto donde el voltaje sube más rápido dentro de esa fase |
| **Duración de la fase CV** | `step` | `Step Time` del paso `CV Chg` |
| **Razón CV** | `step` | `Step Time` de `CV Chg` dividido por la suma de `CC Chg` más `CV Chg` |
| **Carga en fase CV** | `step` | `Capacity(Ah)` de `CV Chg` dividido por la capacidad de carga total del ciclo |
| **Temperatura** | canal auxiliar | Promedio de la temperatura medida durante la descarga |
| **Tasa de carga** | `step` y `test` | Corriente del paso `CC Chg` dividida por la capacidad nominal |
| **SoH, la variable objetivo** | `cycle` | `DChg. Cap.(Ah)` del ciclo dividido por la mediana de los primeros cinco ciclos, por cien |

La referencia del SoH es la mediana de los primeros cinco ciclos y no el ciclo 1, porque los primeros ciclos
traen transitorios de formación.

El número de ciclo y cualquier variable derivada de la capacidad **no entran al modelo**. Si entraran, el
modelo reconstruiría el SoH en vez de estimarlo.

## 6. Qué condiciones conviene cubrir

| Condición | Niveles sugeridos | Por qué |
|---|---|---|
| **Temperatura** | Al menos uno bajo 20 °C, además del ambiente | Ninguna de las seis fuentes públicas de este trabajo baja de 20 °C, y el contraste con Sandia muestra que es justo ahí donde el NMC cambia de comportamiento y se degrada más rápido. Es el vacío más grande del conjunto de datos |
| **Tasa de descarga** | C/2 como referencia, y una tasa alta | En LFP, Sandia muestra que a 3 C la degradación se acelera de forma evidente. En NMC, entre C/2 y 3 C no se vio efecto claro |
| **Profundidad de descarga** | Descarga completa como referencia | Si se ensaya a descarga parcial, aplicar la sección 4 sin excepción |
| **Réplicas** | Tres celdas por condición | Con dos no se distingue una celda rara de un efecto real |

## 7. Control de calidad del dato

Tres problemas que aparecieron en los repositorios públicos de este trabajo y que conviene revisar antes de
dar un ensayo por bueno.

**Capacidades imposibles.** Ciclos con capacidad de descarga de hasta el doble de la nominal, por agregación
de dos descargas en un mismo registro. Se detectan filtrando los valores sobre 1,15 veces la capacidad
inicial.

**Tiempos imposibles.** Duraciones de descarga de días, cuando un ciclo dura horas, porque el tiempo se
calcula como máximo menos mínimo y el ciclo incluye reposos largos. Se detectan mirando los percentiles 99 y
99,9 de cada variable de tiempo.

**Capacidad inicial sobre el 100 %.** Varias fuentes parten sobre su capacidad nominal, hasta 108,6 % en una
de ellas. No es un error del ensayo, es que la celda real entrega más que su nominal. Se resuelve con una
referencia por celda, no con la nominal del fabricante.

## 8. Cuánto demora, con números de este trabajo

Ciclos necesarios para llegar a cada nivel de SoH, mediana de las celdas de este trabajo.

| Química y fuente | Hasta 85 % | Hasta 70 % | Hasta 60 % |
|---|---|---|---|
| NMC, Tongji | 179 | no llega | no llega |
| NMC, UConn | 767 | 2.096 | no llega la mayoría |
| LFP, Ampère-Lyon | 801 | 2.001 | 2.801 |
| LFP, HUST | 1.450 | no llega | no llega |

Un ciclo completo a C/2 con sus reposos toma del orden de cinco horas. Llegar a 60 % de SoH partiendo de una
celda nueva son miles de ciclos, o sea más de un año de ensayo continuo por celda.

**La consecuencia práctica es importante.** Con un ciclador y unos meses, una celda nueva alcanza el tramo
alto y no más. Los tramos bajos, que son los que deciden si una celda sirve para segunda vida, solo se
consiguen de dos maneras. Con envejecimiento acelerado, subiendo temperatura y tasa, o **ensayando celdas
que ya llegan degradadas**, que es justamente el caso de las celdas retiradas que recibe el laboratorio.

## 9. Lista de verificación antes de iniciar un ensayo

1. Capacidad nominal declarada en el ensayo.
2. Condiciones de registro en 10 s o 10 mV o 50 mA, nunca en cero.
3. Paso `CV Chg` presente, con corte en C/20.
4. Descarga completa hasta el voltaje mínimo de la química.
5. Canal de temperatura activo, con la sonda en la celda.
6. Pruebas de referencia cada 50 ciclos, marcadas en el `Step Name`, si se cicla a descarga parcial.
7. Tres réplicas por condición.
8. Nombre del ensayo con química, temperatura, tasa y réplica.
9. Exportar con las hojas `cycle`, `step` y `record`, no solo el resumen por ciclo.

## 10. Lo que queda por definir con el laboratorio

Dos cosas que este protocolo deja abiertas a propósito, porque son del laboratorio y no de este trabajo.

**Los voltajes de corte por química.** En el proyecto quedaron como valores de prueba y nunca se validaron.

**Los rangos de validez de cada variable**, para el control de calidad automático. Sin ellos, el filtro de la
sección 7 funciona con umbrales genéricos.

---

# Revisión del 28 de noviembre de 2026

Lo anterior sigue siendo válido. Esta revisión agrega cuatro cosas que se aprendieron después de
escribirlo, tres de ellas por errores detectados al integrar fuentes nuevas.

## R1. El proyecto pasó de seis a ocho fuentes, y los conjuntos cambiaron

Donde el texto anterior dice seis repositorios, ahora son **ocho**, con 526 celdas y 105.160 ciclos.
Y el conjunto de variables **ya no es el mismo para las dos químicas**.

| Química | Variables que usa el modelo entregado |
|---|---|
| **NMC** | voltaje medio de descarga, pendiente dV/dt media, pendiente dV/dt máxima, tasa de carga |
| **LFP** | las cuatro anteriores más voltaje mínimo, duración de la fase CV, razón CV, fracción de carga en CV y temperatura |

**Pero el protocolo de ensayo no se simplifica por eso.** Hay que registrar todo igual. Las
variables de la fase de voltaje constante salieron del conjunto de NMC porque **dos fuentes
públicas no las midieron**, no porque no sirvan. Si el laboratorio las registra, su modelo propio
puede usarlas y estará mejor que el entregado.

## R2. El voltaje de corte de descarga tiene que ser el mismo entre ensayos

**Este es el aprendizaje más caro de la integración.** Una de las fuentes nuevas corta la descarga
en 3,000 V mientras las otras cuatro de la misma química cortan en 2,500 V. Resultado, el voltaje
mínimo dejó de ser una señal de degradación y pasó a ser **un identificador perfecto de la fuente**.
Hubo que sacar la variable del conjunto.

**Qué hacer.** Fijar el voltaje de corte de descarga una vez, dejarlo documentado, y **no cambiarlo
entre lotes**. Si por alguna razón hay que cambiarlo, el lote nuevo no es comparable con el anterior
y hay que declararlo.

## R3. Registrar la duración de la descarga, no solo las pendientes

La pendiente dV/dt quedó expresada en voltios por segundo, y eso **depende de cuánto dura la
descarga**, que a su vez depende del tamaño de la celda y de la tasa de corriente. Medido, las
pendientes de una celda pouch de 69,5 Ah son 20 veces menores que las de una 18650 a la misma
química, y esa es la causa más probable de que el modelo no transfiera entre formatos.

**Qué hacer.** Dejar registrada la duración total de cada fase, que el Neware ya entrega en la hoja
`step`. Con eso la pendiente se puede normalizar después y el dato queda disponible aunque hoy no
se use.

## R4. El modelo entregado no sirve sin recalibrar, y hay que presupuestarlo

Está medido que un modelo entrenado en otros laboratorios **no funciona con celdas propias**, falla
en seis de ocho casos al probarlo contra un laboratorio no visto. El procedimiento de recalibración
no es opcional, es parte de la puesta en marcha.

| Celdas caracterizadas con este protocolo | Error esperado | Qué permite |
|---|---|---|
| 3 | 2,3 a 4,8 puntos | nada confiable |
| 8 | 2,0 a 3,8 | empieza a servir |
| **12** | **1,6 a 3,2** | **ya sirve para decidir destino** |
| 20 | 1,4 a 2,9 | equivale al modelo de este trabajo |
| 30 | la mejora se aplana | no vale la pena seguir |

**Qué hacer.** Planificar entre **12 y 20 celdas** de la población que se va a evaluar, ensayadas
con este protocolo completo y llevadas hasta al menos 70% de salud, antes de confiar en una
estimación. Después se corre `herramienta/recalibrar.py` y queda el modelo propio del laboratorio.

## R5. Resumen de lo que no se puede arreglar después

| Si el ensayo no registró | Qué se pierde |
|---|---|
| La fase de voltaje constante | Tres variables, y en LFP son la segunda en importancia |
| El registro fino, cada 10 s o 10 mV | Las dos pendientes dV/dt, que son las que más informan en LFP |
| La temperatura | Una variable en LFP, y la posibilidad de declararla como condición |
| La capacidad nominal de placa | El estado de salud no es comparable con ninguna otra celda |
| El mismo voltaje de corte entre lotes | La comparabilidad entre lotes, sin aviso |
