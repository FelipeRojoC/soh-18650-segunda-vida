# ISU-ILCC integrado. Qué cambió y qué se concluye

27-11-2026. Reproducible con `proyecto/features_isu.py` y `proyecto/integrar_isu.py`.
Tablas en `Entregables/08_Con_ISU/tablas/`, conjunto integrado en
`salida_notebook/datasetglobal_v2.csv`.

---

## 1. Qué se extrajo

De los 251 archivos de `RPT_json.zip` se procesaron **211 celdas**, con 4.674 chequeos de
caracterización, de los cuales **1.681 caen dentro de la ventana de 85 a 60% de SoH**, en 162
celdas. El SoH mínimo alcanzado es 46,5% y **82 de las 211 celdas bajan de 70%**.

Las 40 celdas restantes quedaron fuera porque sus chequeos no permiten calcular las variables, y
eso queda registrado en `_resumen_celdas.csv`.

**Dos errores propios que aparecieron al escribir el lector y se corrigieron.** La corriente de
descarga ya viene con signo negativo en el archivo, así que invertirla dejaba todo positivo y el
cálculo no detectaba ninguna descarga. Y algunos chequeos traen varios ensayos pegados, con cien
veces más muestras que el resto de la misma celda, así que se descartan comparando contra la
mediana de esa celda.

---

## 2. El problema que apareció, y es de los importantes

Al comparar las escalas con las otras fuentes de NMC apareció **una huella de protocolo perfecta**.

| Variable | ISU-ILCC | Tongji | XJTU | UConn | LG |
|---|---|---|---|---|---|
| **Voltaje mínimo, V** | **3,000** | 2,500 | 2,500 | 2,500 | 2,500 |
| Voltaje medio de descarga, V | 3,74 | 3,26 | 3,51 | 3,60 | 3,37 |
| Tasa de carga | 0,20 | 0,50 | 2,0 | 1,5 | 1,06 |

**ISU corta la descarga en 3,000 voltios y las otras cuatro fuentes en 2,500.** El voltaje mínimo
dejaría de ser una señal y pasaría a ser un identificador perfecto de la fuente. Un modelo con esa
variable no aprendería degradación, aprendería a reconocer el laboratorio.

**Se saca, y cuesta poco.** El voltaje mínimo era la variable más débil del conjunto, con 0,09 de
importancia en NMC. Y la temperatura también sale, porque ISU no la entrega y el archivo de
condiciones está en otro recurso del repositorio que no se pudo descargar.

**El costo está medido antes de decidir.** Sacar la temperatura del NMC cuesta 0,09 puntos de RMSE,
de 1,892 a 1,986, dentro de una desviación de 0,67. Sacar además el voltaje mínimo deja el conjunto
de NMC en **cuatro variables**, con 2,03 puntos.

---

## 3. Lo que ISU aporta a la cobertura

| NMC bajo 70% de SoH | Sin ISU | **Con ISU** |
|---|---|---|
| Ciclos | 764 | **1.178** |
| Celdas | 45 | **126** |
| Fuentes independientes | 2 | **3** |

Y las tres fuentes ahora son de distinta naturaleza, una cilíndrica con puntos de chequeo
espaciados, una pouch automotriz de 69,5 Ah y una pouch de laboratorio de 250 mAh.

---

## 4. El resultado decisivo, medido de forma justa

Comparar el error global con y sin ISU no sirve, porque al agregar ISU también cambia la población
sobre la que se evalúa. **Así que se evaluó sobre exactamente las mismas celdas en los dos casos,
las que no son de ISU**, y lo único que cambia es si ISU estuvo o no en el entrenamiento.

| Tramo | Sin ISU | **Con ISU** | Línea base |
|---|---|---|---|
| Alto, 85 a 70 | 1,681 | **1,666** | 3,98 |
| **Bajo, 70 a 60** | 7,754 | **6,970** | 14,70 |

**En el tramo alto no cambia nada, y en el tramo bajo el error baja 0,78 puntos, un 10%.**

Es exactamente lo que se esperaba de una fuente que aporta casi todo su peso bajo 70%. **ISU mejora
justo donde el trabajo era más débil y no estorba donde ya era fuerte.**

**Decisión. ISU entra al conjunto.**

---

## 5. Lo que no mejora, y hay que decirlo

**La transferencia a un laboratorio no visto sigue fallando.** Con ISU dentro, el modelo le gana a
la línea base en **2 de 8 casos**. Dejando ISU fuera da 8,71 contra 7,44 de la base, o sea tampoco
transfiere hacia ella, igual que las demás.

**El error global de NMC sube**, de 2,03 a 2,53 en validación cruzada. Pero esa subida es un
artefacto de comparación, porque con ISU dentro el conjunto de prueba incluye celdas de ISU, que
son más difíciles. La comparación justa es la de la sección 4.

---

## 6. Lo que se confirma, y es importante

**El orden de importancia sigue siendo estable entre tramos**, ahora con 126 celdas bajo 70% en
vez de 45. Correlación de orden entre el tramo alto y el bajo, **+0,80 en NMC y +0,93 en LFP**.

Eso refuerza la conclusión de que **la ventana de 85 a 60% es un solo régimen**, porque ahora está
medida con una base mucho más amplia en la zona degradada, que era justo donde quedaba la duda.

**El ranking de NMC con las cuatro variables.**

| | Tramo alto | Tramo bajo |
|---|---|---|
| 1 | voltaje medio de descarga, 2,83 | voltaje medio de descarga, 2,49 |
| 2 | pendiente dV/dt media, 1,67 | pendiente dV/dt media, 1,83 |
| 3 | pendiente dV/dt máxima, 0,78 | tasa de carga, 0,94 |
| 4 | tasa de carga, 0,28 | pendiente dV/dt máxima, 0,66 |

Las dos primeras no cambian de lugar. Las dos últimas intercambian, y sus intervalos se solapan.

---

## 7. Caso de negocio, recalculado el mismo día

Sobre el conjunto integrado, con validación cruzada por celda y quince mediciones, promediando
todos los umbrales entre 62,5% y 83% de SoH.

| Cómo se decide | NMC | LFP |
|---|---|---|
| A ciegas, sin medir | 18,2% | 26,1% |
| Con los ciclos de uso, lo que trae la ficha del equipo | 9,8% | 12,5% |
| **Con la herramienta** | **6,8%** | **7,5%** |

**Y los dos tipos de error, que no cuestan lo mismo.** Con la herramienta, en NMC acepta de más un
4,1% y rechaza de más un 2,7%. En LFP, 3,4% y 4,2%. El peor umbral individual da 12,7% y 14,6%.

**La cifra bajó respecto de lo reportado antes y hay que decir por qué.** Se reportaba 2,2% en NMC.
Esa cifra venía de **una sola partición** y de un conjunto sin ISU. Con quince particiones y el
conjunto integrado, que es más diverso, queda en 6,8%. **La mejora frente a decidir con los ciclos
de uso es de 1,4 veces en NMC y 1,7 en LFP, no del doble.** Frente a no medir nada sigue siendo
grande, de 18,2% a 6,8%.

**Aviso declarado.** En ISU-ILCC y UConn-ILCC la columna de ciclo es el índice del punto de chequeo
y no un conteo de ciclos. Es monótona con el uso, así que sirve como historial, pero no es la misma
magnitud que en las otras fuentes.

**Modelos finales guardados** en `Entregables/08_Con_ISU/modelos/`, entrenados sobre todo el
conjunto integrado, con las variables y la fecha registradas dentro del archivo.

---

## 8. Lo que queda pendiente

**El archivo de condiciones de ISU.** La descarga quedó bloqueada. Si se consigue, se recupera la
temperatura y NMC vuelve a cinco variables.

**Las 40 celdas que no se procesaron.** Vale la pena revisar dos de ellas para ver si es un
problema del lector o de los datos.

---

## 9. Minibitácora, en simple

1. Escribí un lector que abre el archivo comprimido sin descomprimirlo entero y saca las variables de cada chequeo.
2. Usé las mismas definiciones del notebook de la ETL, ejecutándolas, para que no se desincronicen.
3. Al probarlo con cuatro celdas no salía nada, y encontré que estaba invirtiendo el signo de la corriente que ya venía bien.
4. También encontré chequeos con cien veces más muestras que el resto, que son varios ensayos pegados, y los descarté.
5. Procesé las 251 celdas en 46 segundos y salieron 211 buenas con 1.681 filas dentro de la ventana.
6. Comparé las escalas con las otras fuentes y descubrí que ISU corta la descarga en 3 voltios y las demás en 2,5.
7. Esa variable habría sido un identificador de la fuente, así que la saqué, y medí que cuesta poco.
8. Comparé el error entrenando con y sin ISU, pero evaluando siempre sobre las mismas celdas, para que fuera justo.
9. En el tramo bajo el error baja un 10% y en el alto no cambia, así que ISU entra.
10. Comprobé que el orden de importancia sigue estable, ahora con 126 celdas bajo 70% en vez de 45.
