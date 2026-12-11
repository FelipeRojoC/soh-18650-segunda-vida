# ¿Entra la resistencia interna? Sí, y es la variable más informativa medida hasta hoy

27-11-2026. Reproducible con `proyecto/resistencia_interna_mit.py`. Salida cruda en
`informe/RESULTADO_RESISTENCIA_INTERNA.txt`.

---

## 1. Qué se hizo

De las siete fuentes que entrenan, **solo MIT-Stanford entrega resistencia interna medida por
ciclo**. Se extrajo de los 18 GB de archivos crudos, tomando la mediana por ciclo de cada celda, y
se probó si agregarla al conjunto mejora la estimación.

| | |
|---|---|
| Ciclos en la ventana de 85 a 60% | 7.089 |
| Celdas | 130 |
| Ciclos con resistencia disponible | 7.089, el **100%** |
| Rango medido | 14,76 a 24,41 mΩ, mediana 18,96 |

---

## 2. El resultado

**La resistencia interna es la variable con más señal de todas las medidas en el proyecto.**

Correlación de rangos de Spearman con el estado de salud, medida dentro de cada celda, en 110
celdas.

| Variable | Correlación dentro de la celda |
|---|---|
| **Resistencia interna** | **-0,991** |
| Razón CV, la mejor hasta hoy en NMC | 0,985 |
| Voltaje medio de descarga en LFP | 0,916 |
| Voltaje mínimo, la más débil | 0,037 |

**Y mejora el modelo.** Partición por celda completa, 104 celdas de entrenamiento y 26 de prueba,
sin solapamiento.

| Conjunto de variables | Error en puntos de SoH | R² |
|---|---|---|
| Línea base, decir el promedio | 2,528 | 0,000 |
| Las nueve actuales | 1,241 | 0,759 |
| **Las nueve más la resistencia** | **1,155** | **0,791** |
| Solo la resistencia, sin las otras nueve | 1,834 | 0,473 |

Agregarla mejora un **7,0%**. Y por sí sola, una única variable le gana a la línea base.

---

## 3. Por qué esto importa más de lo que parece

**Es la única variable del conjunto que se puede medir en una celda desconocida sin ciclarla.**

Las otras nueve exigen un ciclo completo de carga y descarga, entre dos y ocho horas de ciclador
por celda. La resistencia interna se mide con un pulso de corriente de unos segundos. Para una
planta que recibe celdas retiradas y necesita clasificarlas, esa diferencia es la que separa
evaluar cien celdas al día de evaluar cinco.

Dicho en la lógica del giro operativo del proyecto, **la resistencia interna es la variable de
triage y las otras nueve son la variable de confirmación.**

---

## 4. Por qué no entra al conjunto principal, todavía

| Fuente | Química | ¿Trae resistencia interna? |
|---|---|---|
| MIT-Stanford | LFP | **sí, por ciclo y completa** |
| Ampère-Lyon | LFP | solo en los archivos de caracterización, no por ciclo |
| HUST | LFP | no |
| Tongji | NMC | no |
| XJTU | NMC | no |
| UConn-ILCC | NMC | no |
| LG-E71A | NMC | pulso de 100 A, no procesado |

Agregarla al `datasetglobal` dejaría fuera seis de las siete fuentes. Y para **NMC no hay ninguna
fuente** con esta variable, así que la mitad del trabajo se quedaría sin ella.

**Lo que sí se puede hacer, y es lo que corresponde.** Reportarla como un resultado propio medido
en LFP, y convertirla en una **recomendación para el protocolo de ciclado de la UCN**, que sí puede
medirla desde el primer ensayo.

---

## 5. La objeción que te pueden hacer, y la respuesta

**Objeción.** Una correlación de -0,991 es sospechosamente alta, ¿no será circularidad como la
capacidad de descarga?

**Respuesta.** No, y la diferencia es precisa. La capacidad de descarga está excluida porque el
estado de salud **se calcula dividiéndola** por la nominal, o sea el objetivo se deriva de la
entrada por construcción. La resistencia interna es una **medición física independiente**, obtenida
del salto de tensión ante un escalón de corriente, que no participa en el cálculo del estado de
salud. Que esté muy correlacionada no es circularidad, es que el aumento de resistencia **es** uno
de los mecanismos de degradación.

**La prueba de que la distinción es real.** El criterio que excluye al número de ciclo es que no se
puede observar en una celda que llega sola y sin historia. La resistencia interna sí se puede
observar en esa misma celda, en segundos. Ese es exactamente el criterio operativo del proyecto.

---

## 6. Qué se propone

1. Reportar la resistencia interna como resultado medido en LFP, con el 7,0% de mejora y la
   correlación de -0,991.
2. **No** incorporarla al conjunto principal, y decir por qué.
3. Llevarla como recomendación concreta al protocolo de ciclado de la UCN, porque el ciclador
   Neware puede medirla y ninguna fuente pública de NMC la trae.
4. Dejarla declarada como la primera variable a incorporar si el trabajo continúa.

---

## 7. Minibitácora, en simple

1. Busqué en los datos crudos de MIT-Stanford la columna de resistencia interna, que son 18 GB en 140 archivos.
2. Saqué un valor por ciclo de cada celda, tomando la mediana, y comprobé que estaba en el 100% de los ciclos.
3. Medí cuánto se parece esa resistencia a la salud de la celda, dentro de cada celda, y dio 0,991 de 1, lo más alto de todo el proyecto.
4. Entrené dos veces, con las nueve variables y con las nueve más la resistencia, partiendo por celda completa.
5. El error bajó de 1,241 a 1,155 puntos, o sea mejora un 7%.
6. Probé también usándola sola, y hasta sola le gana a adivinar el promedio.
7. Revisé qué otras fuentes la traen y resultó que ninguna más, así que no puede entrar al conjunto principal.
8. Dejé escrita la respuesta a la objeción de que la correlación es demasiado alta.
