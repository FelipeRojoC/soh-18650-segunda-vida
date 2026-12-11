# Por qué el modelo no transfiere entre laboratorios, con el mecanismo medido

Escrito el 17 de noviembre de 2026. Lo genera `informe/senal_o_huella.py` y deja sus tablas en
`salida_notebook/modelos/`, en `senal_o_huella.csv`, `correlacion_por_fuente.csv`,
`identifica_laboratorio.csv` y `ablacion_pendientes_LFP.csv`.

Hasta ahora la falta de transferencia estaba **medida** pero no **explicada**. Se sabía que el R² sobre una
fuente externa es negativo y que tres intentos de corregirlo fallaron, y se reportaba como limitación. Ahora
hay un mecanismo, y es mejor material de informe que la sola constatación.

## 0. La hipótesis que se probó y resultó falsa

Se sospechaba que la pendiente dV/dt máxima no era una señal de degradación sino una huella del ensayo, es
decir que el modelo la usaba para reconocer de qué celda venía el ciclo y no para medir su estado. La
sospecha venía de una correlación de orden de +0,09 con el estado de salud dentro de cada celda.

**La hipótesis es falsa y conviene dejarlo escrito.** Ese +0,09 estaba mal calculado, porque mezclaba las
celdas de la fuente externa con las de entrenamiento. Calculado solo sobre las fuentes de entrenamiento da
+0,72, y la ablación lo confirma, sacar esa variable del modelo empeora todo.

Lo que apareció al corregir el cálculo es bastante más importante.

## 1. La misma variable se relaciona con el estado de salud en direcciones opuestas según el laboratorio

Correlación de orden entre la variable y el estado de salud, medida **dentro de cada celda** y luego
resumida por fuente con la mediana.

| Química | Variable | Fuente | Celdas | Correlación | Papel |
|---|---|---|---|---|---|
| LFP | Pendiente dV/dt máxima | Ampère-Lyon | 20 | **-0,95** | entrenamiento |
| LFP | Pendiente dV/dt máxima | HUST | 77 | **+0,82** | entrenamiento |
| LFP | Pendiente dV/dt máxima | MIT-Stanford | 130 | -0,10 | externa |
| LFP | Pendiente dV/dt media | Ampère-Lyon | 20 | -0,94 | entrenamiento |
| LFP | Pendiente dV/dt media | HUST | 77 | -0,96 | entrenamiento |
| LFP | Pendiente dV/dt media | MIT-Stanford | 130 | -0,33 | externa |
| NMC | Pendiente dV/dt media | Tongji | 51 | -0,79 | entrenamiento |
| NMC | Pendiente dV/dt media | UConn-ILCC | 44 | -1,00 | entrenamiento |
| NMC | Pendiente dV/dt media | XJTU | 39 | -0,98 | externa |

**El hallazgo está en las dos primeras filas.** En Ampère-Lyon, cuando la pendiente máxima sube el estado de
salud baja. En HUST pasa exactamente lo contrario. No es una diferencia de magnitud, es una inversión de
signo, de -0,95 a +0,82, y las dos fuentes están dentro del conjunto de entrenamiento.

Un modelo entrenado con las dos no puede aprender una sola regla. Tiene que aprender dos reglas opuestas y
decidir cuál aplicar, lo que solo puede hacer si es capaz de reconocer de qué laboratorio viene el ciclo.

La fila de la pendiente media muestra el contraste. Ahí el signo es el mismo en las tres fuentes de LFP y en
las tres de NMC, y por eso es la variable que más informa en NMC y la que se comporta de forma estable.

## 2. Cualquier variable, por sí sola, delata el laboratorio

Exactitud balanceada de un árbol de tres cortes que recibe **una sola variable** e intenta adivinar de qué
laboratorio viene el ciclo, con validación cruzada por celda. Con tres fuentes, el azar es 0,33.

| Variable | NMC | LFP |
|---|---|---|
| Voltaje medio de descarga | 0,87 | **1,00** |
| Voltaje mínimo | 0,76 | 0,96 |
| Pendiente dV/dt media | **1,00** | **1,00** |
| Pendiente dV/dt máxima | 0,83 | **1,00** |
| Temperatura | **1,00** | **1,00** |
| Tasa de carga | **1,00** | 0,67 |
| Duración de la fase CV | sin dato | 0,67 |
| Razón CV | sin dato | 0,89 |
| Carga en fase CV | sin dato | 0,90 |
| **Todas juntas** | **1,00** | **1,00** |

Con todas las variables el laboratorio se identifica sin error en las dos químicas. Y en varios casos basta
una sola variable para lograrlo.

Eso significa que **el modelo nunca estima a ciegas**. Siempre sabe en qué laboratorio está, aunque nadie se
lo haya dicho, porque los rangos de cada fuente no se solapan. Puede entonces aprender una regla por
laboratorio, lo que explica el error bajo dentro de las fuentes conocidas y el error alto en una fuente
nueva, donde no hay ninguna regla aprendida que aplicar.

## 3. La ablación, que descarta la explicación simple

Si una variable fuera solo una etiqueta del laboratorio y no aportara información del estado, sacarla no
debería costar precisión. Se probó en LFP con Random Forest.

| Juego de variables | Validación cruzada | Prueba | Fuente externa | R² externa |
|---|---|---|---|---|
| Las nueve de hoy | 2,293 | 2,562 | 5,734 | -4,758 |
| Sin la pendiente dV/dt máxima | 2,452 | 2,896 | 6,337 | -6,033 |
| Sin ninguna de las dos pendientes | 2,601 | 2,660 | **5,624** | **-4,540** |

Sacar solo la pendiente máxima empeora las tres columnas, así que esa variable sí aporta información real
del estado y no es una etiqueta vacía.

Sacar las dos pendientes a la vez empeora la validación cruzada y la prueba, pero **mejora levemente la
fuente externa**, de 5,734 a 5,624. Es una mejora pequeña y no resuelve el problema, el R² sigue siendo
negativo, pero apunta en la dirección del mecanismo. Las variables que más ayudan dentro del laboratorio son
también las que peor viajan.

## 4. Lo que esto permite afirmar

**El problema no es el modelo, es la representación.** Las nueve variables son suficientes para identificar
el laboratorio sin error, y al menos una de ellas cambia de signo entre dos laboratorios de entrenamiento. Un
algoritmo supervisado, cualquiera, va a aprovechar esa información porque le baja el error. No hay ajuste de
hiperparámetros que lo evite, y eso es coherente con que las tres pruebas de corrección anteriores hayan
fallado.

**Por eso la validación con celdas de la misma fuente infla el resultado.** Una celda nueva de un laboratorio
conocido se beneficia de la regla aprendida para ese laboratorio. Una celda de un laboratorio nuevo no.

**Y por eso el método sirve como herramienta de triaje dentro de un régimen de ensayo**, que es como está
declarado el alcance de uso, y no como estimador universal.

## 5. Cómo escribirlo en el informe

Esto cambia la sección de limitaciones de una constatación a una explicación con mecanismo, lo que es más
fuerte y más defendible.

**Antes.** El modelo no transfiere entre laboratorios, el R² es negativo en fuente externa, se probaron tres
correcciones y ninguna funcionó.

**Ahora.** El modelo no transfiere porque las variables de entrada identifican el laboratorio sin error, y
porque la relación entre una variable y el estado de salud llega a invertirse entre dos laboratorios de
entrenamiento, de -0,95 a +0,82. El modelo aprende reglas por laboratorio en vez de una regla general, lo que
explica tanto el error bajo dentro de las fuentes conocidas como el alto en una fuente nueva, y explica
también por qué ninguna de las tres correcciones probadas funcionó.

Va en la sección 5.2, junto a la validación externa, y en la 6.3 como limitación con su causa.

## 6. Qué lo cerraría del todo

**Medir si la inversión de signo es física o es de protocolo.** Ampère-Lyon cicla a 50 °C y con descarga
parcial al 70 %, HUST a 30 °C y con descarga completa. La inversión podría venir de ahí y no de la química.
Es una pregunta para Nicolás Araya, y es concreta.

**Probar una representación que no delate el laboratorio.** Si una variable adimensional baja la exactitud
de identificación de 1,00 a algo cercano al azar sin perder precisión dentro del laboratorio, esa es la
dirección correcta. Es la prueba que convendría correr antes de intentar adaptación de dominio.

**Repetir la identificación con celdas del laboratorio de la UCN**, cuando existan, para saber si el ciclador
propio cae dentro del rango de alguna fuente pública o forma un cuarto grupo separado.
