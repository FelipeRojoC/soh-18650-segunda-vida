# Protocolo de normalización entre celdas y entre laboratorios

Escrito el 25-11-2026. Responde al requisito de Felipe de que el método de normalización esté
**confirmado, justificado, comprobable y con sentido físico**, porque pasa a ser parte del protocolo
con que se demuestra que los modelos sirven para celdas distintas de las que se usaron para entrenar.

Todo lo que aparece acá está medido sobre los datos del proyecto. No hay nada supuesto. Donde falta
medir, está dicho que falta.

---

## 1. Cuál es el problema, medido

La degradación se ve casi perfecta **dentro de cada celda**, y se deshace **al juntar celdas**. Esto
se midió con la correlación de orden de Spearman entre cada variable y el SoH, de dos formas. La
primera junta todas las filas de la química. La segunda la calcula celda por celda y toma la mediana.

**NMC, 134 celdas de Tongji, UConn-ILCC y XJTU, 21.321 ciclos dentro de la ventana 85 a 60%**

| Variable | Juntando todo | Dentro de cada celda | Lo que se pierde al juntar |
|---|---|---|---|
| Carga en fase CV sobre nominal | -0,218 | **-0,652** | 0,433 |
| Duración de la fase CV | -0,616 | **-0,958** | 0,342 |
| Pendiente dV/dt media | -0,604 | **-0,942** | 0,338 |
| Razón CV | -0,747 | **-0,985** | 0,238 |
| Voltaje medio de descarga | 0,761 | **0,919** | 0,158 |
| Tasa de carga | 0,145 | 0,230 | 0,085 |
| Voltaje mínimo | -0,001 | 0,014 | 0,013 |
| Pendiente dV/dt máxima | -0,467 | -0,361 | -0,106 |
| Temperatura | -0,133 | 0,016 | -0,117 |

**LFP, 227 celdas de HUST, Ampère-Lyon y MIT-Stanford, 81.324 ciclos dentro de la ventana**

| Variable | Juntando todo | Dentro de cada celda | Lo que se pierde al juntar |
|---|---|---|---|
| Voltaje medio de descarga | 0,083 | **0,916** | 0,833 |
| Pendiente dV/dt media | -0,026 | **-0,605** | 0,578 |
| Razón CV | 0,099 | **-0,604** | 0,505 |
| Carga en fase CV sobre nominal | 0,042 | **-0,285** | 0,244 |
| Duración de la fase CV | 0,024 | -0,089 | 0,065 |
| Pendiente dV/dt máxima | -0,082 | 0,088 | 0,006 |
| Voltaje mínimo | 0,052 | -0,037 | -0,016 |
| **Temperatura** | -0,516 | 0,150 | -0,366, **y cambia de signo** |
| **Tasa de carga** | 0,458 | 0,028 | -0,431 |

**LG E71A, las 3 celdas pouch automotrices de 69,5 Ah que entran a la ventana, 834 ciclos**

| Variable | Juntando todo | Dentro de cada celda | Lo que se pierde al juntar |
|---|---|---|---|
| Carga en fase CV sobre nominal | -0,105 | **-0,808** | 0,703 |
| Razón CV | -0,148 | **-0,843** | 0,695 |
| Duración de la fase CV | -0,189 | **-0,792** | 0,603 |
| Voltaje medio de descarga | 0,712 | **0,847** | 0,134 |
| Temperatura medida | -0,070 | 0,035 | -0,035 |
| Voltaje mínimo | 0,122 | -0,015 | -0,107 |
| **Pendiente dV/dt media** | -0,518 | -0,204 | -0,314 |
| **Pendiente dV/dQ normalizada** | -0,547 | -0,205 | -0,342 |
| **Pendiente dV/dt máxima** | -0,437 | -0,024 | -0,413 |
| **Tasa de carga** | 0,561 | 0,034 | -0,527 |

**Las tres tablas dicen lo mismo.** En las variables que de verdad miden degradación, la correlación
dentro de la celda va de 0,60 a 0,99, y al juntar celdas cae entre 0,13 y 0,83 puntos. Con tres
conjuntos independientes, dos químicas, 364 celdas y tres formatos distintos, el patrón se repite,
así que no es un accidente de una base.

**Y aparecen dos variables que engañan.** La temperatura en LFP y la tasa de carga en las tres
tablas se ven informativas al juntar todo y no informan nada dentro de la celda. La temperatura en
LFP incluso **cambia de signo**, -0,516 juntando y +0,150 dentro. Eso es la firma de un factor de
confusión, no de una causa. Lo que ocurre es que las celdas ensayadas a temperatura alta llegaron a
SoH más bajo, así que al juntar, la temperatura predice el SoH sin que la temperatura de ese ciclo
tenga nada que ver con el estado de esa celda en ese momento.

---

## 2. El criterio, antes de elegir el método

Cualquier normalización necesita una **referencia**, un número por el que dividir. El criterio que
decide cuáles referencias se pueden usar sale del uso real, no de la estadística.

> **Una celda de segunda vida llega sola, usada, y sin historia.** Nadie entrega con ella la medición
> de cuando era nueva, ni el promedio de su lote. Entonces la referencia tiene que poder obtenerse de
> **la placa del fabricante** y de **una sola caracterización de recepción**, hecha a una condición
> declarada. Nada más.

Con eso quedan clasificadas todas las referencias posibles.

| Referencia | Se puede obtener de una celda que llega sola | Veredicto |
|---|---|---|
| Capacidad nominal de placa | Sí, viene impresa | **Sirve** |
| Ventana de voltaje de la química | Sí, de la hoja de datos | **Sirve** |
| Corriente de la fase de corriente constante del propio ciclo | Sí, se mide en el mismo ciclo | **Sirve** |
| Otra magnitud del mismo ciclo, para hacer un cociente | Sí | **Sirve** |
| Valor de la celda en un ciclo de recepción a condición declarada | Sí, se mide al recibirla | **Sirve** |
| Valor de la celda cuando era nueva | No, no existe ese dato | **No sirve** |
| Media y desviación de la base de datos de origen | No, requiere una población | **No sirve** |
| Media y desviación del laboratorio de destino | No, requiere tener muchas celdas antes de evaluar la primera | **No sirve** |

**Esto descarta de entrada las dos opciones que el notebook de la ETL tiene escritas como
alternativas.** `estandarizar_base`, que lleva cada variable a media cero y desviación uno dentro de
cada base, necesita conocer la población de destino antes de evaluar una celda, y por eso no se puede
aplicar a una celda que llega sola. `relativo_inicial`, que divide por el valor inicial de la celda,
necesita el dato de cuando era nueva, que en segunda vida no existe. Las dos pueden dar buenos
números en una validación cruzada y **ninguna de las dos se puede ejecutar en la aplicación real**,
que es exactamente el tipo de resultado que invalida un trabajo cuando alguien lo revisa.

---

## 3. Hay que separar dos problemas distintos

Se venían tratando como uno y son dos, con causas distintas y arreglos distintos.

**Problema 1, el tamaño de la celda.** Una celda de 69,5 amperios-hora entrega más amperios-hora, más
watt-hora y tarda más en cargar que una de 2,0, al margen de lo sana que esté. Cualquier variable con
unidades de carga, de energía o de tiempo arrastra el tamaño.

*Arreglo,* dividir por una magnitud de placa. Capacidad nominal para las cargas, energía nominal para
las energías, y para los tiempos usar un cociente del propio ciclo en vez del tiempo en segundos.

*Está demostrado.* La prueba del 25-11 entrenó el mismo bosque aleatorio sobre celdas de Sandia de
3,0 amperios-hora y lo evaluó sobre XJTU, de 2,0. Con variables absolutas el error al pasar de un
laboratorio a otro fue de **28,41 puntos de SoH**. Con las mismas variables divididas por la
referencia de placa, **1,99 puntos**. Catorce veces mejor, con el error interno idéntico en los dos
casos, 0,28 puntos. El código está en `proyecto/prueba_variables_adimensionales.py` y se puede
volver a correr.

**Problema 2, la condición del ensayo.** Dos celdas iguales, igual de sanas, una ciclada a 0,5C y la
otra a 2C, dan razón CV distinta, pendiente de voltaje distinta y temperatura distinta. Dividir por la
placa **no arregla esto**, y se nota en los números de arriba. La carga en fase CV sobre nominal ya
está dividida por la capacidad nominal y aun así pierde 0,433 puntos en NMC y 0,703 en LG. La razón
CV es un cociente de dos tiempos del mismo ciclo, no tiene unidades, y pierde 0,238 en NMC y 0,505
en LFP.

*Arreglo,* hay tres candidatos y hay que medir cuál gana. Están en la sección siguiente.

**Y hay un resultado negativo que conviene registrar ahora, porque es sobre una variable que el
proyecto ya había diseñado.** `dvdq_norm` es la pendiente de voltaje dividida por la corriente de la
fase de corriente constante y multiplicada por la capacidad nominal, es decir voltios por fracción de
capacidad cargada. Se creó el 27-10 en `consulta_reunion/variables_adimensionales.py` precisamente
para reemplazar la pendiente dV/dt, que depende del tamaño y de la tasa. En LG queda marcada como
factor de confusión igual que la pendiente sin normalizar, -0,547 juntando contra -0,205 dentro de la
celda, contra -0,518 y -0,204 de la pendiente cruda. **Normalizarla no la mejoró.** Son solo 3 celdas
y por eso no alcanza para descartarla, pero sí alcanza para que el ensayo de la sección 5 la pruebe
por separado en vez de darla por buena. En el dataset principal `dvdq_norm` todavía no está incluida,
así que esto hay que volver a medirlo cuando lo esté.

---

## 4. Los tres candidatos a medir

Todos cumplen el criterio de la sección 2. Ninguno usa información que no esté disponible para una
celda que llega sola.

**Candidato A, solo placa.** Dividir por nominal y usar cocientes del propio ciclo. Es lo que hay hoy.
*A favor,* no necesita ninguna medición extra, y ya está demostrado que resuelve el tamaño.
*En contra,* las tablas de la sección 1 muestran que deja la condición del ensayo sin resolver.

**Candidato B, placa más condición como contexto.** Igual que A, y además se le entregan al modelo la
tasa de carga y la temperatura **como variables de contexto declaradas, no como síntomas**. La idea es
que el modelo aprenda una relación distinta para cada condición en vez de promediarlas.
*A favor,* es gratis, los datos ya están, y es la razón por la que se eligieron árboles y no una
regresión, porque un árbol puede partir primero por la condición y después leer el síntoma.
*En contra,* exige declarar en el informe que esas dos variables son contexto y no hallazgo físico,
porque sus correlaciones juntando todo son de confusión. Eso ya está advertido en la Tabla V-2.
*Riesgo que hay que medir,* si una condición aparece en pocas celdas, el modelo puede memorizarla.

**Candidato C, referencia de recepción.** Cada variable se divide por el valor que esa misma celda dio
en **un ciclo de caracterización a condición declarada**, por ejemplo 0,5C y 25 grados. En los datos
históricos ese papel lo cumple el primer ciclo válido del registro de cada celda.
*A favor,* quita el tamaño y la condición de una vez, porque el numerador y el denominador vienen de
la misma celda en el mismo equipo. Es lo que más se parece a lo que el laboratorio de la UCN **puede
hacer de verdad**, porque el ciclador permite correr una caracterización a cada celda que entra.
*En contra, y hay que decirlo,* en los datos históricos el primer ciclo del registro está a SoH
cercano a 100%, y una celda de segunda vida llega a 85% o menos. El denominador no significa lo mismo
en los dos casos. Esa diferencia hay que medirla antes de adoptar C, no suponerla.
*Cómo se mide,* repitiendo el candidato C con el denominador tomado en el primer ciclo dentro de la
ventana, en vez del primer ciclo del registro, y comparando.

---

## 5. Cómo se comprueba, y la regla de decisión

Esto es la parte que hace al método comprobable y no una preferencia.

**El ensayo.** Dejar una fuente completa fuera del entrenamiento, entrenar con las demás y medir el
error sobre la fuente que quedó fuera. Repetirlo dejando fuera cada fuente, una por vez. La partición
siempre por celda completa con `GroupShuffleSplit`, nunca por filas.

**Qué se reporta, por cada candidato y por cada fuente dejada fuera.**

1. Error interno, sobre celdas de las fuentes de entrenamiento no vistas.
2. Error sobre la fuente dejada fuera.
3. El peor de los casos entre todas las fuentes dejadas fuera.
4. La diferencia entre 1 y 2, que es lo que cuesta cambiar de laboratorio.

**La regla de decisión, fijada antes de correr el ensayo para no elegir después de ver los números.**

> Gana el candidato con el **menor error en el peor caso** sobre fuente dejada fuera. Si dos candidatos
> quedan dentro de 0,3 puntos de SoH entre sí en el peor caso, gana el más simple, en el orden A, B, C.
> Un candidato se descarta si su error interno es más de 1,5 veces el del mejor, porque eso significa
> que la normalización está borrando señal real además de ruido.

**El caso adversario, y es el que decide si el protocolo sirve de verdad.** LG E71A es una celda
**pouch automotriz de 69,5 amperios-hora**. Las celdas con que se entrena son 18650 de 2,0 a 3,5
amperios-hora. Son veinte a treinta y cinco veces más chicas, de otro formato y de otra aplicación.
Si la normalización aguanta ese salto, aguanta cualquier cosa que aparezca después. Si no lo aguanta,
el informe tiene que decir con qué celdas vale el modelo y con cuáles no, y eso también es un
resultado legítimo, mucho mejor que afirmar una generalidad que no se sostiene.

**Qué queda registrado para que se pueda repetir.** La tabla completa de la sección 1, el script que
la genera, la tabla de errores del ensayo de la sección 5, la semilla aleatoria, y las versiones de
las librerías que ya están en `requirements.txt`.

---

## 6. Lo que ya está demostrado y lo que falta

| Afirmación | Estado | Evidencia |
|---|---|---|
| Las variables con unidades de carga, energía o tiempo no se pueden comparar entre celdas de distinto tamaño | **Demostrado** | 28,41 contra 1,99 puntos de SoH, `prueba_variables_adimensionales.py` |
| La señal de degradación está dentro de cada celda y se deshace al juntar celdas | **Medido en 364 celdas, 2 químicas, 6 fuentes** | Las tres tablas de la sección 1 |
| La temperatura y la tasa de carga son factores de confusión entre celdas, no síntomas | **Medido** | Cambio de signo en LFP, -0,516 juntando contra +0,150 dentro |
| Dividir por la placa no alcanza para la condición del ensayo | **Medido** | La carga en fase CV ya está dividida por nominal y pierde 0,433 en NMC |
| Llevar cada variable a media cero y desviación uno por base no sirve para el uso real | **Argumentado, no es cuestión de medir** | Necesita la población de destino, sección 2 |
| Cuál de los tres candidatos gana | **Falta correr el ensayo** | Sección 5 |
| Normalizar la pendiente de voltaje por corriente y nominal la arregla | **Medido en LG y NO la arregla,** falta en el dataset principal | `dvdq_norm`, -0,547 juntando contra -0,205 dentro |
| Si el modelo entrenado en 18650 sirve en pouch de 69,5 amperios-hora | **Falta, y es el ensayo que más importa** | LG ya está limpia y lista, 834 ciclos en ventana |

---

## 7. Lo que hay que decidir con el profesor y con el investigador

**Para Italo.** La regla de decisión de la sección 5, los umbrales de 0,3 puntos y 1,5 veces están
puestos por mí y conviene que queden visados. Y si el informe reporta el candidato ganador solamente
o la tabla completa de los tres, que es más honesto y ocupa media página.

**Para Nicolás.** Si el ciclador de la UCN puede correr una caracterización de recepción a condición
fija, 0,5C y 25 grados, a cada celda que entra. De eso depende que el candidato C sea aplicable en el
laboratorio y no solo en los datos históricos. Si la respuesta es que sí, el protocolo de ciclado
tiene que incluir ese ciclo de referencia explícitamente.

---

## 8. Minibitácora en lenguaje llano

1. **Pregunté a los datos si una variable significa lo mismo en dos celdas distintas.** Medí cuánto
   acompaña cada variable al estado de salud, primero dentro de una sola celda y después juntando
   todas. Si significara lo mismo, los dos números serían parecidos.
2. **No son parecidos.** Dentro de una celda la relación es casi perfecta, hasta 0,99 de 1. Al juntar
   celdas se cae hasta 0,13. Lo comprobé en 364 celdas, dos químicas y seis bases distintas, así que
   no es casualidad de una base.
3. **Encontré dos variables que engañan.** La temperatura y la tasa de carga parecen predecir el
   estado de salud cuando se juntan todas las celdas, y adentro de cada celda no predicen nada. La
   temperatura en LFP hasta se da vuelta, apunta para un lado juntando y para el otro adentro. Eso
   significa que no son síntomas de desgaste, son condiciones del ensayo.
4. **Puse un criterio para elegir el método, y el criterio viene del uso real, no de la estadística.**
   Una celda usada llega sola, sin su historia. Entonces solo se puede dividir por algo que esté en la
   placa del fabricante o que se mida en una prueba de recepción. Con ese criterio quedaron fuera las
   dos alternativas que el notebook tenía escritas, porque las dos necesitan datos que en la vida real
   no se tienen.
5. **Separé el problema en dos,** porque los venía tratando como uno. El tamaño de la celda, que ya
   está resuelto y demostrado. Y la condición del ensayo, que no está resuelta y no se arregla con lo
   mismo.
6. **Dejé escrito el ensayo que decide,** con la regla de decisión fijada **antes** de correrlo, para
   que no se pueda acomodar el resultado después. Y dejé dicho cuál es la prueba más difícil, que es
   pasar de celdas 18650 chicas a la celda de auto de 69,5 amperios-hora.
7. **Lo que queda,** correr ese ensayo. Los datos ya están listos.
