# Protocolo de selección de las variables de entrada

27-11-2026. Escrito por lo que pidió Italo, detallar por qué se usaron esas variables, qué hace
cada una, cuál fue el protocolo para elegirlas y por qué se descartaron unas y otras no.

Lámina para la presentación en `informe/figuras/Figura_seleccion_variables.png`, reproducible con
`proyecto/figura_seleccion_variables.py`. Las correlaciones salen de
`proyecto/salida_pouch/normalizacion_dentro_vs_juntas.csv`.

---

## 1. Primero, aclarar el número

El anteproyecto define **ocho parámetros operacionales de ciclado**. El trabajo entrena con **nueve
variables por ciclo**. No son listas contradictorias, son dos niveles distintos.

Un parámetro del anteproyecto, por ejemplo voltajes de celda, se desarrolla en varias variables
calculables, voltaje medio de descarga y voltaje mínimo. Y tres parámetros del anteproyecto no
llegan a ninguna variable, porque se descartaron.

> **Si te preguntan, la frase es esta.** De los ocho parámetros del anteproyecto, tres sobreviven al
> filtro y se desarrollan en nueve variables por ciclo.

---

## 2. El protocolo, cuatro criterios aplicados en orden

El orden importa, porque un criterio descarta antes de que el siguiente llegue a aplicarse. Los
cuatro se fijaron **antes** de medir el desempeño de ningún modelo.

**Criterio 1, no puede reconstruir el objetivo.** El estado de salud se calcula como capacidad de
descarga dividida por capacidad nominal. Cualquier variable que permita recomponer esa división
queda fuera, aunque prediga perfecto. Un modelo que usa la capacidad no estima la salud, la copia.

**Criterio 2, no puede ser el índice del tiempo.** El estado de salud baja de forma monótona con el
número de ciclo. Un modelo que recibe el número de ciclo aprende la trayectoria de esa celda en ese
laboratorio y no la relación física que se quiere caracterizar.

**Criterio 3, tiene que variar dentro de las fuentes que entrenan.** Una variable constante no
aporta información. Y una variable que solo varía en una fuente que no entrena, tampoco.

**Criterio 4, tiene que estar disponible en la mayoría de las fuentes.** Una variable presente en
dos de siete fuentes obliga a imputar en las cinco restantes, y la imputación introduce
exactamente el tipo de artefacto por laboratorio que el trabajo intenta evitar.

---

## 3. Qué pasó con cada uno de los ocho parámetros

| Parámetro del anteproyecto | Resultado | Criterio que lo decidió | Evidencia |
|---|---|---|---|
| Voltajes de celda, máximo, mínimo y medio | **Entran el medio y el mínimo** | 3 para el máximo | El máximo de cada ciclo es el voltaje de corte de carga, fijado por el protocolo, así que no varía |
| Corrientes y regímenes de ciclado | **Entra la tasa de carga** | se mantiene, declarada como condición | Varía entre fuentes y dentro de varias de ellas |
| Perfiles de temperatura | **Entra la temperatura** | se mantiene, declarada como condición | Varía en Tongji, XJTU y Ampère-Lyon. En MIT-Stanford y HUST es fija |
| Capacidades de carga y descarga | **Se descarta** | 1 | La de descarga es el numerador del estado de salud. La de carga se correlaciona con ella en 0,9998 medido en Sandia |
| Eficiencia coulómbica | **Se descarta** | 1 | Es el cociente de las dos capacidades, ambas ya excluidas. Su mediana medida es 0,9998, o sea es casi una constante |
| Profundidad de descarga | **Se descarta como entrada** | 3 | Solo varía en Sandia, que no entrena porque no entrega serie temporal. En las siete fuentes que entrenan es fija |
| Número de ciclos acumulados | **Se descarta** | 2 | Por construcción |
| Resistencia interna | **Se descarta** | 4 | Solo la miden MIT-Stanford y Ampère-Lyon, dos de siete |

**Las cinco variables derivadas que se agregan.** De la forma de la curva, que el anteproyecto cubre
al pedir la serie de voltaje y corriente, salen dos pendientes dV/dt, media y máxima, y tres
descriptores de la fase de voltaje constante de la carga, su duración, su razón respecto del total
y la fracción de carga que entra en esa fase. Suman nueve con las cuatro directas.

---

## 4. Qué hace cada variable, en una línea

| Variable | Qué mide | Qué significa cuando cambia |
|---|---|---|
| Voltaje medio de descarga | Promedio del voltaje durante toda la descarga | Al subir la resistencia interna la celda entrega la misma carga a menor voltaje, así que el promedio baja |
| Voltaje mínimo | Voltaje más bajo al final de la descarga | En LFP la meseta es plana y la información se concentra en el extremo final. En NMC es redundante |
| Pendiente dV/dt media | Velocidad promedio a la que cae el voltaje | Describe la forma completa de la curva de descarga |
| Pendiente dV/dt máxima | Caída más brusca dentro de la descarga | Capta el punto más abrupto. Deja de existir cuando la curva se aplana |
| Duración de la fase CV | Segundos a voltaje constante durante la carga | La celda envejecida llega antes al corte y necesita más tiempo a voltaje constante |
| Razón CV | Proporción de la fase de voltaje constante sobre la carga total | Es el primer síntoma que aparece en la carga |
| Carga en fase CV | Fracción de los ampere hora que entran a voltaje constante | Cuando la celda está muy degradada casi toda la carga entra en esa fase. Es la firma del aumento de resistencia |
| Temperatura | Temperatura del ensayo | **No es un síntoma, es una condición.** Sitúa a la celda en su régimen de envejecimiento |
| Tasa de carga | Corriente de carga en múltiplos de la nominal | Misma advertencia, es condición de ensayo |

---

## 5. La comprobación, cuánta señal trae cada una

Correlación de rangos de Spearman con el estado de salud, en valor absoluto, calculada **dentro de
cada celda** y resumida en la mediana. Se mide dentro de la celda y no sobre el conjunto porque la
señal de degradación es intracelda y se deshace al juntar celdas de tamaños distintos.

| Variable | NMC | LFP | Lectura |
|---|---|---|---|
| Razón CV | **0,99** | 0,60 | la más informativa en NMC |
| Duración de la fase CV | **0,96** | 0,09 | muy fuerte en NMC y casi nula en LFP |
| Pendiente dV/dt media | **0,94** | 0,60 | fuerte en las dos |
| Voltaje medio de descarga | **0,92** | **0,92** | la única fuerte y pareja en ambas químicas |
| Carga en fase CV | 0,65 | 0,29 | aporta sobre todo en el tramo bajo |
| Pendiente dV/dt máxima | 0,36 | 0,09 | débil |
| Tasa de carga | 0,23 | 0,03 | condición de ensayo |
| Temperatura | 0,02 | 0,15 | condición de ensayo |
| Voltaje mínimo | 0,01 | 0,04 | **la más débil de las nueve** |

**Tres cosas que esta tabla obliga a decir y que conviene decir tú antes de que te las pregunten.**

Primero, **el voltaje mínimo casi no aporta en ninguna de las dos químicas** y es la primera
candidata a salir del conjunto. Se mantiene hoy porque el anteproyecto lo declara y sacarlo a
destiempo obligaría a rehacer la comparación.

Segundo, **la temperatura y la tasa de carga invierten su comportamiento al juntar celdas.** En LFP
la temperatura da -0,52 juntando y +0,15 dentro de la celda, y la tasa de carga da 0,46 juntando y
0,03 dentro. O sea, juntando parecen informativas y no lo son, están actuando como etiqueta del
laboratorio de origen. Por eso van declaradas como condición de ensayo y no como síntoma.

Tercero, **los tres descriptores de la fase de voltaje constante son el bloque más fuerte en NMC y
el más débil en LFP.** Eso es coherente con la física, la meseta plana del LFP hace que la carga a
voltaje constante informe menos, y es parte del resultado del trabajo, no un defecto del método.

---

## 6. Qué no se hizo, y por qué

**No se usó selección automática de variables.** Ni eliminación recursiva ni regularización que
anule coeficientes. La razón es que el objetivo del trabajo es caracterizar la contribución de cada
variable por tramo, y un procedimiento que elimina variables antes de medir impide esa
caracterización. Greenbank & Howey (2022) sí usan selección automática, con el objetivo distinto de
predecir y no de caracterizar.

**No se aplicó un umbral de correlación para descartar.** La tabla de la sección 5 se calculó
**después** de fijar el conjunto, justamente para que no fuera un criterio de selección disfrazado.
El umbral de 0,30 que aparece en la lámina es una referencia de lectura y no una regla aplicada.

---

## 7. Minibitácora, en simple

1. Conté cuántas variables hay de verdad y de dónde sale cada una, porque el anteproyecto habla de ocho y el trabajo usa nueve.
2. Escribí los cuatro filtros con que se eligieron, en el orden en que se aplicaron.
3. Revisé uno por uno los ocho parámetros del anteproyecto y anoté qué pasó con cada uno y por qué.
4. Expliqué en una línea qué mide cada una de las nueve que quedaron.
5. Medí cuánta información trae cada una dentro de cada celda y lo puse en una tabla.
6. Marqué las tres cosas incómodas que salen de esa tabla, para que las digas tú y no te las pregunten.
7. Anoté qué cosas no se hicieron a propósito, para que no parezcan olvidos.
