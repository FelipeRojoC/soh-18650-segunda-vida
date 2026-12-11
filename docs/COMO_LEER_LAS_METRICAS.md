# Cómo se leen las métricas, con tus números del 16 de noviembre

## 1. Lo primero, hay dos familias y se leen al revés

| Familia | Métricas | El mejor valor | El peor valor |
|---|---|---|---|
| Métricas de error | RMSE, MAE | 0, significa que no te equivocaste nunca | No tienen techo, mientras más grande peor |
| Métricas de puntaje | Exactitud, precisión, recall, F1, R² | 1, significa perfecto | 0 en las cuatro primeras. El R² puede bajar de 0 y ponerse negativo |

Respondiendo tu pregunta directo. **F1 igual a 1 es lo bueno, F1 cerca de 0 es lo malo.** Un F1 de 0,3 es
malo y uno de 0,9 es muy bueno. Lo mismo con exactitud, precisión y recall. En cambio un RMSE de 0,3 es
buenísimo y uno de 11 es malo, porque ahí el 0 es la perfección.

La regla para no confundirse es mirar la unidad. Si la métrica está en puntos de SoH, como RMSE y MAE, es un
error y quieres que sea chica. Si no tiene unidad y va de 0 a 1, es un puntaje y quieres que sea grande.

## 2. Las métricas de clasificación, una por una

Todo esto sale de la matriz de confusión. Esta es la tuya, Random Forest en NMC sobre el conjunto de prueba.
Las filas son el tramo real y las columnas son el que predijo el modelo. La diagonal son los aciertos.

|  | pred 60-65 | pred 65-70 | pred 70-75 | pred 75-80 | pred 80-85 |
|---|---|---|---|---|---|
| **real 60-65** | **17** | 2 | 0 | 0 | 0 |
| **real 65-70** | 4 | **19** | 0 | 0 | 0 |
| **real 70-75** | 0 | 24 | **656** | 157 | 1 |
| **real 75-80** | 0 | 0 | 54 | **1020** | 263 |
| **real 80-85** | 0 | 0 | 0 | 61 | **1607** |

**Exactitud**, en inglés accuracy. De todos los ciclos, qué porcentaje quedó bien clasificado. Es la suma de
la diagonal dividida por el total. La tuya da 0,85, o sea 85 de cada 100 ciclos caen en su tramo.

Su trampa es que con clases desbalanceadas engaña. En tu validación externa de LFP solo quedan dos tramos y
uno tiene el 84 % de los ciclos, así que un modelo que diga siempre "80-85" sin mirar nada saca 0,835 de
exactitud. Tu Random Forest saca 0,18 ahí. Por eso la exactitud sola no sirve para decidir.

**Precisión**, precision. Cuando el modelo dice un tramo, qué tan seguido acierta. Se lee por columna.
En tu tramo 65 a 70, el modelo lo predijo 45 veces y acertó 19, así que la precisión es 0,42. Baja, y la
razón está a la vista en la matriz, 24 ciclos que en realidad son 70 a 75 se predicen como 65 a 70.

**Recall**, también llamada sensibilidad o exhaustividad. De los ciclos que de verdad son de ese tramo,
cuántos encontró. Se lee por fila. En el tramo 65 a 70 hay 23 ciclos reales y encontró 19, recall 0,83.

La diferencia importa. Precisión alta y recall bajo es un modelo tacaño, dice poco pero cuando dice acierta.
Precisión baja y recall alto es un modelo generoso, encuentra casi todo pero levanta muchas falsas alarmas.
Tu tramo 65 a 70 es el segundo caso.

Para tu trabajo el recall pesa más en los tramos bajos. Si una celda está de verdad en 60 a 65 y el modelo la
manda a 75 a 80, la das por mejor de lo que es y la mandas a segunda vida sin que corresponda. El error en
esa dirección es más caro que al revés.

**F1**. Junta precisión y recall en un número, con la media armónica, que castiga el desbalance. Si precisión
es 0,42 y recall 0,83, el F1 no es 0,62 sino 0,56, porque la media armónica tira para abajo cuando una de las
dos está mala. Es la métrica honesta cuando te importan las dos cosas.

**Soporte**, support. No es una métrica, es cuántos ciclos reales hay de esa clase. Sirve para saber de cuánto
te puedes fiar. Un F1 de 0,85 calculado sobre 19 ciclos es mucho más frágil que uno sobre 1668.

## 3. Macro y ponderado, la diferencia que te cambia el diagnóstico

**Macro** promedia la métrica de cada tramo dándoles el mismo peso, como si todos los tramos valieran igual.
**Ponderado**, weighted, promedia pesando por cuántos ciclos tiene cada tramo, así que los tramos grandes
mandan.

En tu NMC de hoy, la exactitud da 0,85 y el F1 macro da 0,79. La diferencia es el tramo 65 a 70, que tiene 23
ciclos y por eso casi no se nota en la exactitud, pero en macro pesa lo mismo que el tramo de 1668 ciclos.

**Usa macro.** Tu trabajo es caracterizar por tramos, y el tramo con menos datos es justamente el que decide
si una celda sirve o no. Si reportas solo el ponderado, estás escondiendo el tramo que importa.

## 4. Las métricas de regresión del SoH

**MAE**, error absoluto medio. En promedio, cuántos puntos de SoH te equivocas. Es la más fácil de explicar
en la defensa. Tu MAE de 0,91 en NMC quiere decir que si el SoH real es 72 %, el modelo dice algo entre 71 y
73 % casi siempre.

**RMSE**, raíz del error cuadrático medio. Lo mismo pero elevando al cuadrado antes de promediar, así que
castiga más los errores grandes. Si RMSE y MAE están cerca, como tu 1,20 y 0,91, los errores son parejos. Si
el RMSE es mucho más grande que el MAE, hay unos pocos ciclos muy mal predichos tirando el promedio.

**R²**, coeficiente de determinación. Compara tu modelo contra el modelo más tonto posible, que es decir
siempre el promedio. R² de 1 es perfecto, 0 significa que no lo haces mejor que decir el promedio, y negativo
significa que lo haces **peor** que decir el promedio.

Tu R² de 0,92 en prueba está bien. Tu R² de 16,6 negativo en la fuente externa significa que ahí el modelo es
peor que no tener modelo. No es un detalle, es el resultado central del diagnóstico de hoy.

## 5. Las dos referencias con las que se compara todo

**Línea base mayoritaria.** Un clasificador que siempre dice la clase más común. Si tu modelo no le gana
claramente, no aprendió nada. En tu prueba le ganas con comodidad, 0,85 contra 0,43 en NMC. En la externa de
LFP la línea base te gana, 0,835 contra 0,18.

**Validación cruzada por celda**, GroupKFold. Parte el entrenamiento en grupos de celdas completas y entrena
varias veces dejando un grupo afuera. Da un rango en vez de un número suelto, así sabes si el resultado
aguanta o si dependió de cómo quedó partido. La tuya da RMSE 1,61 en NMC y 2,62 en LFP. Esta es la métrica
con la que hay que ajustar hiperparámetros, no con prueba.

## 6. Todos tus números de hoy, con veredicto

Clasificación por tramo, Random Forest.

| Dónde | Exactitud | Precisión macro | Recall macro | F1 macro | Veredicto |
|---|---|---|---|---|---|
| NMC prueba | 0,854 | 0,768 | 0,846 | 0,791 | Bueno, publicable |
| NMC externa | 0,440 | 0,251 | 0,156 | 0,183 | Malo, peor que la línea base |
| LFP prueba | 0,715 | 0,748 | 0,750 | 0,747 | Aceptable, mejorable |
| LFP externa | 0,180 | 0,352 | 0,397 | 0,177 | Malo, peor que la línea base |

Recall por tramo en prueba, que es lo que de verdad hay que mirar.

| Tramo | NMC | LFP |
|---|---|---|
| 80-85 | 0,96 | 0,66 |
| 75-80 | 0,76 | 0,62 |
| 70-75 | 0,78 | 0,78 |
| 65-70 | 0,83 | 0,72 |
| 60-65 | 0,90 | 0,98 |

Regresión del SoH, Random Forest.

| Dónde | MAE | RMSE | R² | Veredicto |
|---|---|---|---|---|
| NMC prueba | 0,91 | 1,20 | 0,918 | Muy bueno |
| NMC externa | 10,64 | 11,62 | negativo | Malo |
| LFP prueba | 1,95 | 2,77 | 0,848 | Bueno |
| LFP externa | 5,45 | 5,96 | negativo | Malo |

## 7. Los valores que yo exigiría en este trabajo

No son estándares de la literatura, son los que defiendo yo para este caso y con esta ventana de 25 puntos
de SoH. Están puestos de modo que el modelo sirva para decidir el destino de una celda.

| Métrica | Mínimo aceptable | Meta | Hoy |
|---|---|---|---|
| MAE en prueba | 2,5 puntos de SoH | 1,5 puntos | NMC 0,91 cumple, LFP 1,95 cumple |
| RMSE en prueba | 3,5 puntos | 2 puntos | NMC 1,20 cumple, LFP 2,77 falta |
| R² en prueba | 0,80 | 0,90 | NMC 0,92 cumple, LFP 0,85 falta |
| F1 macro en prueba | 0,75 | 0,85 | NMC 0,79 cumple, LFP 0,75 justo |
| Recall de cada tramo | 0,70, ninguno en 0 | 0,80 | NMC cumple, LFP falla en 80-85 y 75-80 |
| Ventaja sobre la línea base | El doble de F1 macro | Más | Cumple en prueba, falla en externa |
| R² en fuente externa | Mayor que 0 | 0,50 | No cumple en ninguna |

La justificación del MAE es la que uso para defenderlo. Tus tramos miden 5 puntos de SoH. Un error promedio
de 2,5 puntos es medio tramo, que es el máximo tolerable para que la clasificación tenga sentido. Con 1,5
puntos el modelo rara vez cruza el borde de un tramo por error.

La justificación del recall mínimo de 0,70 es que con menos de eso estás perdiendo una de cada tres celdas de
ese tramo, y en los tramos bajos eso significa mandar a segunda vida celdas que no dan.

El umbral de la fuente externa es el que hoy no se cumple y el que define el alcance del trabajo. Si no se
alcanza, la conclusión honesta es que el método sirve dentro de un laboratorio con su propio protocolo, y
eso hay que escribirlo como límite, no esconderlo.

## 8. Qué reportar en el informe

Para cada química y cada modelo, siempre las dos columnas, prueba y fuente externa. Y siempre F1 macro junto
a la exactitud. Con esas dos reglas no te pueden acusar de inflar el resultado, que es exactamente lo que
advierte Barua et al. (2026).
