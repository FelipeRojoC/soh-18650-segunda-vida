# Contraste con Sandia, sección 5.4

16 de noviembre de 2026. `informe/contraste_sandia.py`, `informe/figura_contraste_sandia.py`.

## 1. Qué es este contraste y qué no es

Sandia **no entra al entrenamiento ni a la validación externa**. La validación externa son XJTU en NMC y
MIT-Stanford en LFP, y eso ya está hecho dentro del notebook de entrenamiento.

Sandia se usa para otra cosa. Es el único repositorio con un **diseño factorial**, misma celda y mismo
laboratorio, variando a propósito la temperatura, la profundidad de descarga y la tasa de descarga. Sirve
para saber si lo que nuestros modelos leen como importante se comporta como dice un ensayo controlado.

De las 62 celdas se midieron **43, las de descarga completa**. Las 19 de descarga parcial, 20-80 y 40-60,
quedaron fuera porque intercalan miles de ciclos parciales con pruebas de referencia de descarga completa, y
separarlas con una regla automática no da un resultado confiable. Es el mismo problema que ya había aparecido
con Ampère-Lyon y su DoD de 70 %.

Antes de medir hubo que descartar ciclos con capacidad imposible, de hasta el doble de la nominal. Son
artefactos de agregación, los mismos que ya habían aparecido en la ETL de este proyecto.

## 2. El resultado principal, las dos químicas responden al revés

Ciclos hasta llegar a 90 % de SoH, mediana por nivel de temperatura.

| Química | 15 °C | 25 °C | 35 °C | Lectura |
|---|---|---|---|---|
| **NMC** | 62 | 82 | 104 | El frío acelera la degradación |
| **LFP** | 3.491 | 1.829 | 1.688 | El calor acelera la degradación |

En NMC, a 15 °C la celda pierde los primeros diez puntos de SoH en 62 ciclos y a 35 °C tarda 104, o sea el
frío la degrada casi al doble de rápido. En LFP pasa exactamente lo contrario, a 15 °C aguanta 3.491 ciclos
y a 35 °C solo 1.688.

**Esto respalda una decisión de diseño del trabajo.** Entrenamos un modelo por química, y no uno solo con
las dos. Si se entrenara un modelo mezclado, la temperatura tendría que significar dos cosas opuestas al
mismo tiempo, y el modelo aprendería una contradicción.

## 3. El efecto de la tasa de descarga

En NMC, entre 0,5 C y 3 C a 25 °C no se ve un efecto claro. Los ciclos hasta 90 % quedan entre 71 y 132 sin
orden, y los grupos se traslapan.

En LFP sí se ve, pero de otra forma. A 25 °C, **solo las celdas de 3 C bajan de 90 % dentro del ensayo**, en
1.519 a 2.290 ciclos. Las de 0,5 C, 1 C y 2 C siguen sobre 90 % después de 3.000 a 4.000 ciclos. La tasa
alta de descarga acelera la degradación del LFP de forma evidente.

## 4. Qué dice esto sobre nuestras variables

Nuestros modelos le dan importancia a la temperatura en el tramo alto, 1,02 puntos de SoH en NMC y 0,86 en
LFP, y cero en los tramos bajos.

Sandia confirma que la temperatura **sí cambia la velocidad de degradación**, así que no es ruido. Pero
también muestra que su efecto es de régimen de ensayo y depende de la química, no es un síntoma del estado
de la celda. Eso sostiene la forma en que la tratamos, como condición de ensayo y no como indicador de
salud, que es lo que quedó escrito en la Tabla V-2.

## 5. La limitación que deja al descubierto

Nuestro entrenamiento cubre de 21 a 45 °C en NMC y de 26 a 50 °C en LFP. **Ninguna fuente baja de 20 °C.**

Y Sandia muestra que es justo bajo 20 °C donde el NMC cambia de comportamiento y se degrada más rápido.
Entonces el modelo no ha visto el régimen frío, y no se puede extrapolar a él. Esto va en el Capítulo VI,
en limitaciones y alcance de uso, con una frase corta. El método se validó en celdas ensayadas sobre 20 °C y
no cubre operación en frío.

## 6. Lo que Sandia no puede responder

**Ninguna celda de descarga completa de Sandia llega a 60 % de SoH** dentro de su ensayo. Tres llegan a 70 %.
Así que Sandia no puede corroborar ni desmentir la frontera de 70 % que encontramos con la importancia por
permutación. Esa frontera se sostiene con los datos de Ampère-Lyon y con el contraste dentro de una misma
fuente, no con Sandia.

## 7. Tablas y figura

| Archivo | Qué tiene |
|---|---|
| `salida_notebook/contraste_sandia/sandia_por_celda.csv` | Las 43 celdas con sus condiciones, ciclos a cada umbral y tasas |
| `salida_notebook/contraste_sandia/sandia_efecto_temperatura.csv` | Resumen por química y temperatura |
| `salida_notebook/contraste_sandia/sandia_efecto_tasa.csv` | Resumen por química y tasa de descarga |
| `informe/figuras/Figura_5_4_contraste_sandia.png` | La figura de la sección 5.4 |
