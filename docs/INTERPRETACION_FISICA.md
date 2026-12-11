# Interpretación física de las nueve variables

27-11-2026. Es la parte que Ramesh, Sun & Cao (2025) tienen y este trabajo no. Aquí queda
redactada para que Nicolás la valide o la corrija, en vez de llegar con la pregunta abierta.

> **Cómo leer este documento.** Lo que está en **negrita** es medición propia de este trabajo.
> Lo que está en texto normal es el mecanismo propuesto, tomado de la literatura. **Ninguna de las
> asociaciones mecanismo a variable está verificada experimentalmente en este proyecto**, y así hay
> que declararlo en el informe.

---

## 1. Los cuatro mecanismos de degradación que explican todo lo demás

Antes de ir variable por variable, conviene fijar el vocabulario. La literatura de degradación de
ion-litio trabaja con cuatro mecanismos y casi todo se reduce a ellos.

| Mecanismo | Qué es | Qué le hace a la celda |
|---|---|---|
| **Crecimiento de la capa SEI** | una película sólida que se forma en el ánodo y consume litio y electrolito de forma continua | **sube la resistencia interna** y baja el litio disponible |
| **Pérdida de inventario de litio** | el litio queda atrapado en la SEI o en litio metálico depositado y deja de participar | baja la capacidad |
| **Pérdida de material activo** | el material del electrodo se fractura o se desconecta por los ciclos de expansión y contracción | **cambia la forma de la curva** de voltaje, no solo su altura |
| **Deposición de litio metálico** | a baja temperatura o a corriente de carga alta, el litio se deposita en vez de intercalarse | pérdida rápida de capacidad y riesgo de seguridad |

Dos de ellos tienen consecuencias distintas y eso es lo que permite distinguirlos con las nueve
variables. **El crecimiento de SEI sube la resistencia, lo que corre el voltaje hacia abajo sin
cambiar la forma. La pérdida de material activo cambia la forma de la curva.**

---

## 2. Variable por variable

### 2.1. Las cuatro de la curva de descarga

**Voltaje medio de descarga.** Es el promedio del voltaje a lo largo de toda la descarga.
**Medido, correlación de 0,92 con la salud dentro de la celda, en las dos químicas, la única
variable fuerte y pareja en ambas.** El mecanismo propuesto es el más directo de todos. El voltaje
que se mide en los bornes es el voltaje de circuito abierto menos la caída óhmica, o sea
*V = OCV - I·R*. Al crecer la SEI sube R, y con la misma corriente la celda entrega la misma carga
a menor voltaje. **Es el reflejo del crecimiento de la resistencia interna.**

**Voltaje mínimo.** El voltaje más bajo al final de la descarga. **Medido, 0,01 en NMC y 0,04 en
LFP, la variable más débil de las nueve.** El mecanismo propuesto explica por qué. El corte de
descarga está fijado por el protocolo, así que el mínimo está casi determinado por el equipo y no
por la celda. En LFP la meseta de descarga es plana y la poca información que hay se concentra en
el extremo final, por eso aporta algo más que en NMC, pero sigue siendo poco.

**Pendiente dV/dt media.** La velocidad promedio a la que cae el voltaje. **Medido, 0,94 en NMC y
0,60 en LFP.** Describe la forma completa de la curva. El mecanismo propuesto es la pérdida de
material activo, que al reducir el material disponible comprime la curva de voltaje contra el
estado de carga y hace que el voltaje recorra el mismo rango en menos tiempo.

**Pendiente dV/dt máxima.** La caída más brusca dentro de la descarga. **Medido, 0,36 en NMC y 0,09
en LFP, y correlacionada 0,978 con la pendiente media en NMC.** Capta el punto más abrupto de la
curva, que es donde la pendiente de la curva de circuito abierto es mayor. El mecanismo propuesto
es el mismo que el anterior, y esa es justamente la razón de que estén tan correlacionadas y de que
haya que permutarlas en bloque.

### 2.2. Las tres de la fase de voltaje constante de la carga

Estas tres son las que toman el mando en el tramo bajo, y el mecanismo es el mismo para las tres.

**Qué pasa físicamente.** La carga se hace en dos fases. Primero corriente constante, hasta que la
celda alcanza el voltaje de corte. Después voltaje constante, con la corriente cayendo hasta un
umbral. **Al subir la resistencia interna por el crecimiento de SEI, la celda alcanza el voltaje
de corte antes**, porque parte de ese voltaje es caída óhmica y no estado de carga real. La fase de
corriente constante se acorta y la de voltaje constante se alarga para completar la carga.

| Variable | Qué mide | Medición propia |
|---|---|---|
| **Duración de la fase CV** | segundos a voltaje constante | **0,96 en NMC**, 0,09 en LFP |
| **Razón CV** | proporción de esa fase sobre la carga total | **0,99 en NMC**, 0,60 en LFP |
| **Carga en fase CV** | fracción de los ampere hora que entran a voltaje constante | 0,65 en NMC, 0,29 en LFP |

**Son la firma del aumento de resistencia interna.** Y explican por qué son el bloque más fuerte en
NMC y el más débil en LFP, porque la meseta plana del LFP hace que la fase de voltaje constante
informe menos sobre el estado de carga real.

### 2.3. Las dos condiciones de ensayo

**Temperatura.** **Medido, 0,02 en NMC y 0,15 dentro de la celda, pero -0,52 al juntar celdas en
LFP, o sea cambia de signo.** No es un síntoma de degradación, es la condición que la gobierna. El
mecanismo tiene dos lados. A temperatura alta se acelera la descomposición del electrolito y con
ella el crecimiento de SEI. A temperatura baja la cinética se vuelve lenta y se favorece la
deposición de litio metálico. **Los dos extremos degradan, y esa no monotonía es parte de por qué
la correlación lineal no la captura.**

**Tasa de carga.** **Medido, 0,23 en NMC y 0,03 dentro de la celda, pero 0,46 al juntar en LFP.**
Misma lectura. El mecanismo propuesto es que una corriente de carga alta favorece la deposición de
litio, y en una celda ya envejecida, con resistencia alta, produce calentamiento por efecto Joule
que genera gradientes de temperatura y degradación localizada.

---

## 3. Por qué cambia el orden al cruzar 70%, que es el resultado central

Esta es la hipótesis física que explica el hallazgo principal del trabajo, y es lo que más conviene
que Nicolás revise.

**En el tramo alto, de 85 a 70%, manda la forma de la curva de descarga.** La degradación va
dominada por la pérdida de inventario de litio y por el inicio de la pérdida de material activo. La
resistencia todavía no subió lo suficiente como para alterar mucho la fase de carga. Lo que cambia
es la forma de la curva, y eso lo capturan las pendientes y el voltaje medio.

**En el tramo bajo, de 70 a 60%, manda cuánto le cuesta a la celda terminar de cargarse.** La
resistencia interna ya subió lo suficiente como para que la celda alcance el voltaje de corte mucho
antes, la fase de corriente constante se acorta y casi toda la carga entra a voltaje constante. Los
descriptores de la fase CV toman el mando porque **ahí es donde el aumento de resistencia se hace
visible de forma masiva**.

**Y hay un respaldo independiente.** Ramesh, Sun & Cao (2025) encuentran, con otro conjunto de datos
y con las condiciones de ciclado como entrada en vez de las observables, que **la corriente de carga
pasa de 36% a 66% de contribución a medida que la celda envejece**, y lo atribuyen a que en una
celda con resistencia alta la corriente de carga produce calentamiento por efecto Joule. Es el
mismo relato visto desde el otro lado, **la fase de carga se vuelve el proceso crítico en la celda
envejecida**.

---

## 4. Las cinco preguntas concretas para Nicolás

Están planteadas para que se puedan responder con sí, no, o con una corrección, y no como una
conversación abierta.

1. **¿Es correcto atribuir la caída del voltaje medio de descarga principalmente al aumento de
   resistencia interna por crecimiento de SEI**, o hay otro mecanismo que pese más en NMC y LFP?
2. **¿Es correcto leer el alargamiento de la fase de voltaje constante como firma del aumento de
   resistencia interna?** Es la interpretación de la que depende todo el tramo bajo.
3. **¿Tiene sentido atribuir las pendientes dV/dt a la pérdida de material activo**, o convendría
   asociarlas a otra cosa?
4. **¿Por qué los descriptores de la fase CV informan mucho menos en LFP que en NMC?** La
   explicación propuesta es la meseta plana de la curva de descarga del LFP, y conviene confirmarla.
5. **¿El cambio de régimen en 70% de salud es coherente con lo que se ve en el laboratorio?** Es el
   resultado central y hoy se sostiene solo en la medición estadística.

---

## 5. Lo que hay que escribir en el informe, y cómo

**En el capítulo de resultados**, la tabla de la sección 2 de este documento, con la columna de
mecanismo marcada como propuesta.

**En el capítulo de discusión**, el relato de la sección 3, citando a Ramesh et al. (2025) como
respaldo independiente desde el otro lado del problema.

**En limitaciones**, una frase que no se puede omitir. *La asociación entre cada variable y su
mecanismo de degradación es una interpretación sustentada en la literatura y no una verificación
experimental. Este trabajo no realizó análisis post mortem ni espectroscopía de impedancia, que son
las técnicas que permitirían confirmarla.*

---

## 6. Minibitácora, en simple

1. Fijé los cuatro mecanismos de degradación con que trabaja la literatura, para tener vocabulario común.
2. Separé los dos que importan, uno sube la resistencia y corre el voltaje, el otro cambia la forma de la curva.
3. Fui variable por variable escribiendo qué mide y qué mecanismo la explica.
4. Marqué en negrita lo que está medido en este trabajo y dejé en texto normal lo que es propuesta.
5. Expliqué por qué las tres variables de la fase de carga son la firma del aumento de resistencia.
6. Escribí la hipótesis de por qué cambia el orden de importancia al cruzar 70% de salud.
7. Encontré que el paper de Ramesh dice lo mismo desde el otro lado y lo usé como respaldo.
8. Dejé cinco preguntas cerradas para Nicolás, que se responden con sí, no o una corrección.
9. Escribí la frase de limitación que hay que poner, porque nada de esto está verificado experimentalmente aquí.
