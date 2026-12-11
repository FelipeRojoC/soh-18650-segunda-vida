# Qué se valida y qué no, al 18 de noviembre de 2026

Balance honesto de todo lo medido. Cada fila dice qué afirmación se puede defender, con qué número y de qué
archivo sale. Nada aquí es opinión, todo tiene una medición detrás.

**Resumen en una línea.** Siete afirmaciones quedan validadas, tres quedan validadas con reparos, cinco
quedan refutadas y tres preguntas no se pueden responder con estos datos. El trabajo no se cae, cambia de
conclusión en un punto, el que era su hallazgo central, y gana a cambio una advertencia metodológica que no
tenía y que es un aporte propio.

---

## 0. El resumen en palabras simples

**En un párrafo.** El trabajo logra estimar el estado de salud de una celda mirando solo cómo se comporta al
cargarse y descargarse, sin medirle la capacidad, con un error de poco más de un punto en NMC y de dos y
medio en LFP. También logra decir qué variable pesa más en cada tramo, medido con intervalos de confianza y
confirmado por dos modelos que coinciden en los nueve tramos donde hay datos. Lo que no logra es que ese
modelo sirva en otro laboratorio. Y ahí el aporte no es constatarlo sino explicarlo, porque cualquier
variable permite reconocer de qué laboratorio viene una celda, y la relación entre una variable y el estado
de salud llega a invertir su signo de un laboratorio a otro. De ahí sale el resultado más firme, que dentro
de un mismo laboratorio el orden de importancia es estable en toda la ventana y cambia al pasar a otro, de
modo que lo que manda ese orden es el protocolo de ensayo y no el tramo de degradación. En el camino hubo
que descartar un hallazgo propio, el cambio de régimen en 70 %, que resultó ser el efecto de que bajo ese
punto los datos vienen de un solo laboratorio. Por esa misma razón se clasifica el tramo pero no el destino,
ya que las clases de uso condicionado y reciclaje provienen al cien por ciento de una sola fuente cada una,
de modo que un clasificador acertaría reconociendo el laboratorio y no la celda. Lo que queda entonces es
una herramienta de triaje dentro de la ventana, no una decisión de destino, más un protocolo de ciclado que
no es un resultado sino el experimento que pone a prueba todo lo anterior, porque predice qué orden debería
medirse en la UCN según el protocolo que se use.

**En tres frases, para cuando alguien pregunte rápido.** El modelo estima bien el estado de salud dentro del
laboratorio en que se entrenó y no transfiere a otro, y el trabajo mide por qué. El orden de importancia de
las variables es estable dentro de un laboratorio y cambia entre laboratorios, así que depende del protocolo
de ensayo y no del tramo. Se clasifica el tramo dentro de la ventana pero no el destino de segunda vida,
porque esas clases coinciden exactamente con el laboratorio de origen, de modo que el trabajo entrega triaje
y un protocolo que deja la tesis puesta a prueba.

---

## 1. Lo que SÍ se valida

| Nro | Afirmación | Evidencia | De dónde sale |
|---|---|---|---|
| **V1** | Se puede estimar el estado de salud a partir de nueve variables de ciclado, sin usar capacidad ni ciclos | NMC RMSE 1,17 % en prueba con R² 0,922, contra 3,84 % de la línea base. LFP RMSE 2,56 % con R² 0,870, contra 5,40 % | `metricas_regresion.csv`, `lineas_base.csv` |
| **V2** | La estimación no está inflada por circularidad | Partición por celda, ninguna celda aparece en entrenamiento y prueba a la vez. Validación cruzada agrupada por celda, cinco pliegues repetidos | `dataset_*_particion.csv`, `validacion_cruzada_por_celda.csv` |
| **V3** | Se puede medir qué variable manda en cada tramo de la ventana de segunda vida | Nueve de diez tramos tienen datos suficientes, y en los nueve **los dos modelos coinciden en el líder**, con intervalo del 95 % sobre diez particiones | `importancia_por_tramo_veredicto.csv` |
| **V4** | Dentro de un mismo laboratorio el orden de importancia es estable en toda la ventana de 85 a 60 % | Correlación de orden entre tramos vecinos de +0,60 a +0,88 en Ampère-Lyon, +0,77 en las dos transiciones de Tongji y +1,00 en UConn. La excepción es la primera transición de UConn, que da -0,10 sobre muy pocas celdas | `frontera_dentro_de_fuente.csv` |
| **V5** | Ese orden **no** se conserva al cambiar de laboratorio | Mediana de correlación de orden entre pares de fuentes de +0,54 en NMC y **0,00** en LFP. La variable dominante coincide en uno de tres pares | `acuerdo_entre_fuentes.csv` |
| **V6** | El mecanismo de la falta de transferencia está identificado y medido | Cada variable por separado identifica el laboratorio de origen con exactitud balanceada hasta 1,00, contra 0,33 de azar. La pendiente dV/dt máxima **invierte el signo** entre fuentes, -0,95 en Lyon contra +0,82 en HUST | `identifica_laboratorio.csv`, `correlacion_por_fuente.csv` |
| **V7** | Medir importancia por tramo sobre datos agrupados con cobertura desigual **produce cambios de régimen falsos** | El mismo análisis da 0,051 agrupado y **+0,88** dentro de una sola fuente, en la misma transición. Es el error más grande posible en la dirección contraria | `frontera_tramos_vecinos.csv` contra `frontera_dentro_de_fuente.csv` |

**V7 es un aporte propio.** Es un error que cualquiera que repita este tipo de análisis puede cometer, la
literatura revisada no lo discute, y quedó detectado y corregido con una medición dentro del propio trabajo.

---

## 2. Lo que se valida con reparos

| Nro | Afirmación | Qué la sostiene | Qué le falta |
|---|---|---|---|
| **R1** | Random Forest es el modelo entregado en las dos químicas | Random Forest y XGBoost quedan empatados dentro del intervalo del 95 %, NMC +0,028 [-0,022, +0,079] y LFP -0,001 [-0,060, +0,058]. Se elige el más conservador por parsimonia | Reparo resuelto el 18-11. La sección 5.1 del borrador ya declara de antemano la parsimonia y la comparabilidad que exige el OE3, sin mirar la fuente externa |
| **R2** | Conviene producir el tramo con un clasificador propio y no cortando la estimación | Con Random Forest, el modelo adoptado, el clasificador gana en las dos químicas, NMC +0,038 [+0,023, +0,052] y LFP +0,024 [+0,004, +0,044] | Reparo resuelto el 19-11. Ya está implementado, el notebook entrega el clasificador Random Forest en las dos químicas. En LFP el clasificador XGBoost rinde 0,019 más y se descartó por la regla declarada en 5.2 |
| **R3** | La química cambia la sensibilidad a las condiciones de ensayo | El contraste con Sandia, la única fuente con las dos químicas en un mismo laboratorio y con diseño factorial de temperatura y profundidad de descarga | Sus celdas no bajan del 80 % de estado de salud, así que cierra el efecto de la química sobre la sensibilidad, no sobre el orden de importancia por tramo |

---

## 3. Lo que NO se valida

| Nro | Afirmación que se cae | Con qué se cae |
|---|---|---|
| **N1** | **Que exista un cambio de régimen al cruzar el 70 % de estado de salud en LFP.** Era el hallazgo central hasta el 17 de noviembre | Dentro de Ampère-Lyon, la única fuente de LFP que cubre los cinco tramos, esa transición da **+0,88**, la más parecida de las cuatro. Lo observado agrupado era el paso de una mezcla de HUST y Lyon a solo Lyon |
| **N2** | Que el modelo sirva en un laboratorio nuevo sin reentrenar | RMSE externo de 7,52 % en NMC y 5,73 % en LFP, con R² negativo en los dos casos. Peor que predecir el promedio |
| **N3** | Que la pendiente dV/dt máxima sea solo una huella del laboratorio y haya que quitarla | La ablación la refuta. Sin ella el error empeora en los tres conjuntos, 2,45 contra 2,29 en validación cruzada y 2,90 contra 2,56 en prueba. Lleva señal real además de la huella |
| **N5** | Que se pueda clasificar el **destino** de segunda vida, no solo el tramo | La clase más pequeña tiene 1 celda en NMC y 3 en LFP, y sobre todo **cada clase distinta de segunda vida proviene de un solo laboratorio al 100 %**. Un clasificador acertaría reconociendo el laboratorio, no el estado de la celda |
| **N4** | Que el orden de importancia sea una propiedad de la química | Es una propiedad del par celda y protocolo. El desacuerdo entre fuentes sigue el grado de diferencia de protocolo, máximo frente a Ampère-Lyon, la única a 50 °C y con descarga al 70 % |

---

## 4. Lo que queda sin poder responderse con estos datos

| Nro | Pregunta abierta | Por qué no se puede cerrar | Qué la cerraría |
|---|---|---|---|
| **A1** | ¿La celda LFP cambia de régimen bajo el 70 %? | Bajo el 70 % existe **una sola fuente**. Ninguna medición puede separar celda de laboratorio ahí | Una segunda fuente de LFP que baje del 70 %, o celdas propias de la UCN cicladas a ese rango. Pasa a ser la primera línea de trabajo futuro |
| **A2** | ¿La temperatura pesa más en una química que en otra en la ventana de segunda vida? | Sandia tiene el diseño factorial pero no baja del 80 %. Las fuentes que bajan no varían temperatura de forma controlada | Un diseño propio con temperatura cruzada en las dos químicas, bajando del 80 % |
| **A3** | ¿Los tramos corresponden a usos de segunda vida distintos? | La asignación de tramo a uso estacionario, fotovoltaico o reciclaje está propuesta desde los rangos de la literatura, no validada contra un criterio de aceptación de ningún uso real | Criterios de aceptación de una aplicación concreta, o datos de desempeño en servicio |

---

## 4bis. Qué se clasifica y qué no, para la decisión de segunda vida

| | Alcance |
|---|---|
| **Sí** | Asignar el **tramo** de 5 puntos dentro de la ventana de 85 a 60 %, con F1 macro de 0,825 en NMC y 0,691 en LFP, sobre celdas del mismo laboratorio |
| **No** | Decidir si una celda va a **segunda vida, uso condicionado o reciclaje**, porque esas clases coinciden exactamente con el laboratorio de origen |
| **No** | Asignar un **uso concreto**, almacenamiento estacionario o respaldo fotovoltaico, porque la correspondencia viene de la literatura y no de criterios de aceptación |

En la práctica el trabajo entrega una herramienta de **triaje** dentro de la ventana, que ordena un lote de
celdas retiradas por su estado estimado y permite priorizar cuáles pasan a una caracterización más cara. No
entrega la decisión de destino. El desarrollo está en `CLASIFICACION_DE_DESTINO_Y_QUE_QUEDA.md`.

---

## 5. Entonces, para qué sirve el trabajo

Lo que se entrega, dicho sin adornos.

1. **Un estimador de estado de salud que funciona dentro del régimen de ensayo de las fuentes usadas**, con
   error por debajo del 2,6 % en las dos químicas y sin usar capacidad ni número de ciclos.
2. **Una caracterización por tramos de qué variable manda**, medida con intervalo de confianza y confirmada
   por dos modelos independientes en los nueve tramos con datos.
3. **La demostración medida de que esa caracterización es local al protocolo de ensayo**, con el mecanismo
   identificado, que es lo que la tercera brecha de la revisión pedía y que nadie había comprobado.
4. **Una advertencia metodológica con evidencia propia**, sobre cómo la cobertura desigual de fuentes fabrica
   cambios de régimen que no existen.
5. **Un protocolo de ciclado para el laboratorio de la UCN**, derivado del orden estable dentro de una fuente
   y de las variables que resultaron informativas.

Un resultado negativo bien medido vale lo mismo que uno positivo. Lo que no vale es un resultado positivo
que se cae cuando alguien mira la tabla de cobertura, y eso es exactamente lo que se evitó.

---

## 6. De dónde viene cada número

| Archivo | Qué contiene |
|---|---|
| `salida_notebook/modelos/metricas_regresion.csv` | V1, N2 |
| `salida_notebook/modelos/lineas_base.csv` | V1 |
| `salida_notebook/modelos/validacion_cruzada_por_celda.csv` | V2 |
| `salida_notebook/modelos/importancia_por_tramo_veredicto.csv` | V3 |
| `salida_notebook/modelos/frontera_dentro_de_fuente.csv` | V4, N1 |
| `salida_notebook/modelos/acuerdo_entre_fuentes.csv` | V5, N4 |
| `salida_notebook/modelos/identifica_laboratorio.csv` | V6 |
| `salida_notebook/modelos/correlacion_por_fuente.csv` | V6 |
| `salida_notebook/modelos/ablacion_pendientes_LFP.csv` | N3 |
| `salida_notebook/entrenamiento_prueba/seleccion_modelo_resumen.csv` | R1 |
| `salida_notebook/entrenamiento_prueba/seleccion_clasificador_resumen.csv` | R2 |

Documentos que desarrollan cada punto. `SELECCION_DE_MODELO.md` para R1 y R2, `POR_QUE_NO_TRANSFIERE.md`
para N2, N3 y V6, `BRECHA_3_ORDEN_ENTRE_FUENTES.md` para V5 y N4,
`EL_CAMBIO_DE_REGIMEN_ERA_COMPOSICION.md` para N1, V4 y V7.
