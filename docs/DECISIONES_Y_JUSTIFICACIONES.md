# Decisiones metodológicas y sus justificaciones

**Proyecto:** Caracterización por tramos de la degradación de celdas 18650 NMC y LFP mediante Machine Learning para la evaluación de su potencial de segunda vida
**Autor:** Felipe Ignacio Rojo Cortés, **Profesor guía:** Italo Donoso
**Documento actualizado:** 12-10-2026

---

## Propósito de este documento

Recoge cada decisión tomada, con la evidencia que la sustenta. Está pensado para dos usos: incorporar las justificaciones al anteproyecto y al informe final, y dejar trazabilidad de por qué se descartó lo que se descartó.

Las afirmaciones numéricas provienen de mediciones sobre los datos ya descargados, no de la literatura. Cada una indica sobre qué se midió.

---

## 1. Ventana de estudio

**Decisión:** la ventana es de **85 % a 60 % de SoH**, segmentada en **cinco tramos de cinco puntos**: 85-80, 80-75, 75-70, 70-65 y 65-60.

**Justificación.** El criterio convencional de fin de primera vida sitúa el término del ensayo en el 80 % de capacidad retenida. La literatura reporta que el codo de la curva ocurre entre el 70 % y el 95 % según las condiciones de operación (Zhang et al., 2023), rango que se solapa con la ventana. Empezar en 85 % y no en 80 % permite observar el tramo previo al cambio de régimen, que es donde la hipótesis HC predice que el orden de importancia de las variables comienza a modificarse.

**Consecuencia práctica no evidente.** Al mover el borde superior de 80 % a 85 % entran al estudio fuentes que de otro modo quedarían fuera. Medido sobre los datos descargados, Tongji pasa de no aportar nada a aportar 10.037 ciclos en ventana, más que Sandia NMC con 8.529. Esa diferencia se produce únicamente por el corte superior.

---

## 2. Normalización del estado de salud

**Decisión:** el SoH se calcula dividiendo la capacidad de descarga del ciclo por la **capacidad nominal de la celda comercial**, no por su capacidad inicial medida.

**Justificación.** Normalizar por la capacidad inicial medida asigna un SoH del 100 % a toda celda en su primer ciclo, incluida una que llegue degradada de fábrica. Eso oculta el estado real y hace incomparables los valores entre celdas y entre fuentes. La normalización por nominal preserva la comparabilidad, que es condición necesaria para los experimentos de validación externa E6 y E7.

**Consecuencia que hay que declarar.** El SoH inicial supera habitualmente el 100 %. La celda A123 APR18650M1A tiene 1,1 Ah nominales y entrega alrededor de 1,17 Ah cuando está nueva. Por ello el techo de validez se fija en **110 %** y no en 100 %.

---

## 3. Limpieza del SoH

**Decisión:** tres pasos obligatorios antes de usar cualquier valor de SoH.

| Paso | Parámetro | Evidencia que lo motiva |
|---|---|---|
| Descartar valores imposibles | Fuera del intervalo 20-110 % | En la celda `SNL_18650_NMC_25C_0-100_0.5-0.5C_a` de Sandia aparecieron 4 ciclos con SoH sobre 105 %, uno de ellos al 198 % |
| Suavizar | Mediana móvil centrada de 15 ciclos | En esa misma celda, entre los ciclos 50 y 99 el SoH rebota entre 73,8 % y 92,9 %, un rango de 19 puntos. Entre los ciclos 250 y 299 el rango es de 0,8 puntos. La diferencia es ruido de medición y ciclos tomados en otras condiciones, no degradación |
| Exigir que el umbral se sostenga | 20 ciclos consecutivos | Tomando el primer ciclo con SoH ≤ 80 % en esa celda se obtiene el ciclo 75. Pero en el ciclo 100 la celda está al 91,8 % y en el 400 al 84,3 %. El cruce real es el ciclo 521: un error de **siete veces** |

**Decisión adicional sobre descarga parcial.** El SoH se calcula únicamente sobre ciclos de **descarga completa**. Una celda ciclada en ventana de SOC 40-60 % marca 20,2 % de SoH en el 99 % de sus ciclos sin estar degradada, porque solo recorre un quinto de su capacidad. Medido sobre Sandia: la celda con DoD 0-100 % presenta percentiles de SoH de 80,3 / 86,0 / 91,3, mientras que su equivalente con DoD 40-60 % presenta 20,2 / 20,2 / 20,2. Sandia tiene 19 celdas en ventanas parciales (11 en 20-80 % y 8 en 40-60 %) que requieren tratamiento aparte.

---

## 4. Variables excluidas por circularidad

**Decisión:** quedan excluidas como entradas de los modelos la capacidad de descarga, la **capacidad de carga**, la **energía de descarga**, la eficiencia coulómbica y el número de ciclo.

**Justificación por variable.**

| Variable excluida | Razón | Evidencia |
|---|---|---|
| Capacidad de descarga | El SoH se calcula a partir de ella. Usarla como predictora hace que el objetivo se derive de la entrada | Por construcción |
| **Capacidad de carga** | Difiere de la de descarga solo por la eficiencia coulómbica, que es prácticamente la unidad | Medido en Sandia: eficiencia coulómbica de mediana **0,9998**; correlación entre capacidad de carga y de descarga de **0,9998**. Usarla equivale a copiar la respuesta |
| **Energía de descarga** | Es el producto del voltaje medio por la capacidad de descarga, de modo que arrastra el objetivo casi íntegro | Por construcción |
| Eficiencia coulómbica | Es un cociente entre las dos capacidades, ambas excluidas | Por construcción |
| Número de ciclo | El SoH es monótono decreciente en el número de ciclo. Un modelo con esa entrada aprende la trayectoria temporal, no la relación física | Por construcción |

> **Nota.** La exclusión de la capacidad de carga y de la energía de descarga es un añadido respecto a la versión anterior del anteproyecto, que solo excluía la capacidad de descarga, la eficiencia coulómbica y el número de ciclo. Las dos nuevas exclusiones se sustentan en la medición de correlación indicada.

---

## 5. Las doce variables de degradación

**Decisión:** todas se derivan exclusivamente de **voltaje, corriente, tiempo y temperatura**, que son las cuatro señales que registra un sistema de gestión de baterías durante la operación normal.

**Justificación del criterio.** El propósito operativo del trabajo es reducir el tiempo de caracterización por celda. Una variable que exija descargar la celda por completo no sirve a ese propósito, porque la descarga completa es precisamente el procedimiento que se busca evitar. De ahí que las variables valiosas sean las derivadas de la **curva de carga**, que puede obtenerse sin descargar (Severson et al., 2019; Dubarry y Anseán, 2022).

### De la curva de carga

| Variable | Unidad | Definición |
|---|---|---|
| `tiempo_fase_cc_s` | s | Duración del tramo a corriente constante |
| `tiempo_fase_cv_s` | s | Duración del tramo a voltaje constante |
| `razon_cv` | — | `tiempo_cv / (tiempo_cc + tiempo_cv)` |
| `carga_ventana_v_Ah` | Ah | Carga acumulada entre dos voltajes fijos |
| `pendiente_dvdt_media` | V/s | Pendiente media del voltaje en la fase de corriente constante |
| `pendiente_dvdt_max` | V/s | Pendiente máxima |

### De la curva de descarga

| Variable | Unidad | Definición |
|---|---|---|
| `voltaje_medio_descarga_V` | V | Promedio del voltaje con corriente negativa |
| `voltaje_min_V` | V | Mínimo del voltaje del ciclo |
| `tiempo_descarga_s` | s | Duración de la fase de descarga |

### Térmicas y de resistencia

| Variable | Unidad | Definición |
|---|---|---|
| `temperatura_media_C` | °C | Promedio de la temperatura en el ciclo |
| `delta_temperatura_C` | °C | `T_máxima − T_inicial` del ciclo |
| `resistencia_dc_ohm` | Ω | `\|ΔV\| / \|ΔI\|` en el escalón de corriente |

### Condiciones del ensayo

Un valor por celda, provenientes de los metadatos: `temperatura_consigna_C`, `c_rate_carga`, `c_rate_descarga`, `dod_pct`.

**Advertencia sobre la resistencia DC.** El valor estimado depende de la duración del pulso y del estado de carga en que se mide. Para que sea comparable entre fuentes hay que estandarizar ambas condiciones. Es la variable más delicada del conjunto.

---

## 6. Selección de bases de datos

**Decisión:** el núcleo de modelado se compone de las fuentes que entregan **serie temporal completa** de voltaje, corriente y tiempo. Sandia pasa a cumplir la función de contraste de condiciones.

**Justificación.** Esta es la decisión más importante del documento y revierte la arquitectura anterior, que situaba a Sandia como núcleo del estudio.

### El hallazgo que la motiva

La API pública de BatteryArchive entrega para Sandia únicamente **diez agregados por ciclo**: `ah_c`, `ah_d`, `e_c`, `e_d`, `ah_eff`, `e_eff`, `v_max`, `v_min`, `v_c_mean`, `v_d_mean`. **No entrega corriente ni serie temporal.**

Aplicando las exclusiones por circularidad de la sección 4, de Sandia quedan **cuatro predictores**: los cuatro agregados de voltaje. Ninguno de los descriptores de la curva CC-CV que describe el marco teórico es obtenible.

Se verificó si la serie temporal es alcanzable por otra vía. El panel Redash de BatteryArchive expone una tabla `cycle_timeseries` consultable, pero con tres limitaciones que la hacen inviable: entrega **solo voltaje**, sin corriente; admite **tres ciclos por consulta**; y la resolución es de **20 a 27 muestras por ciclo**, una cada dos minutos. Cubrir las 62 celdas exigiría unas 11.000 consultas de aproximadamente 50 segundos cada una, más de 150 horas de ejecución. Sin corriente no hay fases CC-CV, ni carga en ventana de voltaje, ni resistencia interna.

La documentación de BatteryArchive indica que la descarga en volumen requiere solicitud por correo a `info@batteryarchive.org`. Se decidió no cursar esa solicitud por el riesgo de planificación que introduce en un proyecto de dos meses.

### Fuentes seleccionadas y su función

| Fuente | Química | Celdas | Serie temporal | Función | Justificación |
|---|---|---|---|---|---|
| **Tongji** | NMC | 55 | Sí | Núcleo NMC | 10.037 ciclos en ventana, la mayor contribución NMC. Tres temperaturas de consigna (25/35/45 °C) |
| **XJTU** | NMC | 55 | Sí | Validación externa NMC | **Única fuente NMC con temperatura medida** por ciclo. 9.075 ciclos en ventana |
| **HUST** | LFP | 77 | Sí | Núcleo LFP | 32.288 ciclos en ventana, la mayor contribución del estudio |
| **Ampère-Lyon** | LFP | 20 | Sí | Validación externa LFP | **Única fuente que recorre casi toda la ventana por celda**: 23,5 de los 25 puntos. Celdas con segunda vida real. Mismo modelo de celda que Sandia LFP, lo que aísla el efecto de laboratorio en E6 |
| **MIT-Stanford** | LFP | 140 | Sí | Tramo superior LFP | Temperatura medida y resistencia interna medida. Aporta el tramo 85-77 % |
| **KIT** | NMC | 228 | Sí | Refuerzo NMC | Temperatura medida de 0 a 40 °C. Desciende al 40-50 %. Mismo modelo de celda que Sandia NMC |
| **Sandia** | NMC + LFP | 62 | **No** | Contraste de condiciones | Única fuente con ambas químicas bajo un mismo protocolo y variación deliberada de temperatura, DoD y C-rate |

### Fuentes evaluadas y descartadas

| Fuente | Motivo documentado del descarte |
|---|---|
| UConn-ISU-ILCC (64 celdas LithiumWerks APR18650M1B) | Formato 18650 y química LFP correctos, pero el ensayo **se detiene en el 80 %** de capacidad retenida |
| Second-life grid storage (OSF) | Formato **21700**, no 18650. Seis celdas, descienden solo al 86 % |
| Multi-stage aging dataset (Nature, 2024) | Samsung INR**21700**-50E. Formato incorrecto |
| CALCE INR 18650-20R | Formato y química correctos, pero los ensayos son de estimación de estado de carga y perfiles de conducción, **sin envejecimiento prolongado** |
| CALCE A123 | Química LFP correcta, formato **26650** |
| NASA Prognostics Center | Formato 18650 pero química **LCO**, y solo 30 % de pérdida de capacidad |
| Oxford (en BatteryArchive) | Formato **pouch**, química LCO |
| HNEI (en BatteryArchive) | Formato 18650 pero cátodo **mezclado NMC-LCO** |
| INR18650-LG-3500-MJ1 (Zenodo) | Caracterización de electrodos extraídos, no ciclado de celda completa |

### Corrección a una afirmación del anteproyecto

La versión actual del anteproyecto afirma que MIT-Stanford, HUST y XJTU fueron *"verificados como terminados en el 80 % de capacidad retenida"*. La medición sobre los datos descargados confirma el dato para MIT-Stanford (mínimo 77,0 %) y HUST (71,6 %), **pero no para XJTU**.

Normalizando por su capacidad nominal de 2,0 Ah, XJTU presenta **32 de 55 celdas por debajo del 80 %**, ocho por debajo del 60 %, y un mínimo de **41,7 %**. Aporta 9.075 ciclos dentro de la ventana.

Existe, sin embargo, una razón válida para su exclusión del núcleo: las ocho celdas que descienden por debajo del 70 % pertenecen **en su totalidad** al lote `Batch-6__Sim_satellite`, de operación satelital simulada, régimen no representativo del caso de uso considerado. Las 47 celdas restantes terminan sobre el 70 %.

**Redacción sugerida para el anteproyecto:**

> XJTU se incorpora como fuente de validación externa para la química NMC. Las ocho celdas que descienden por debajo del 70 % de capacidad retenida pertenecen en su totalidad al lote de operación satelital simulada, régimen cuya representatividad respecto del caso de uso se declara como limitación. Su inclusión se justifica por constituir la única fuente NMC con medición de temperatura por ciclo, requisito del objetivo específico OE4.

---

## 7. Separación del entrenamiento por química

**Decisión:** se construyen y entrenan **dos datasets independientes**, uno NMC y uno LFP. Los modelos nunca ven datos de la otra química.

**Justificación medida.** El efecto de la temperatura sobre la velocidad de degradación tiene **signo opuesto según la química**. Medido sobre las celdas de descarga completa de Sandia, en puntos de SoH perdidos cada 100 ciclos:

| Química | 15 °C | 25 °C | 35 °C | Interpretación |
|---|---|---|---|---|
| **NMC** | **8,53** | 3,47 | 3,35 | El frío domina: a 15 °C la degradación es 2,5 veces más rápida que a 35 °C. Consistente con deposición de litio metálico |
| **LFP** | 0,30 | 0,50 | **0,88** | El calor domina: a 35 °C la degradación es 3 veces más rápida que a 15 °C. Consistente con crecimiento de la interfase sólido-electrolito |

Cruzando con Tongji, que cubre 25, 35 y 45 °C en NMC, el patrón completo describe una **U**: el óptimo se sitúa entre 25 y 35 °C y la degradación se acelera hacia ambos extremos.

**Implicación.** Un modelo único entrenado sobre la población mixta promediaría dos efectos de signo contrario y concluiría ausencia de efecto donde existe uno sustantivo en cada dirección. Este es el mismo argumento que el anteproyecto emplea para justificar el recurso a modelos de ensamble frente a modelos lineales, aplicado ahora a la segmentación de la población.

**Efecto secundario favorable.** La separación por química resuelve además un problema de confusión con la fuente. En un modelo único con las seis bases mezcladas, la temperatura es constante dentro de cuatro de ellas, de modo que el modelo la emplearía para identificar el repositorio de origen en lugar de aprender la relación física. Dentro de cada dataset separado la temperatura varía efectivamente: en NMC mediante Tongji (25/35/45 °C), Sandia (15/25/35 °C) y XJTU (medida); en LFP mediante Sandia (15/25/35 °C), Ampère-Lyon (25 y 50 °C) y MIT-Stanford (medida).

---

## 8. Tratamiento de la temperatura

**Decisión:** la temperatura se incorpora como variable del estudio, en **dos columnas separadas**.

| Columna | Qué es | Nivel |
|---|---|---|
| `temperatura_consigna_C` | Condición del ensayo fijada por el laboratorio | Un valor por celda |
| `temperatura_media_C` y `delta_temperatura_C` | Respuesta térmica medida de la celda | Un valor por ciclo |

**Justificación de la separación.** Son magnitudes distintas. La consigna es una condición experimental controlada; la medida es la respuesta de la celda ante esa condición y su propia disipación interna. Mezclarlas en una columna única confunde causa con efecto.

**Disponibilidad real.** Solo XJTU y MIT-Stanford miden temperatura por ciclo entre las fuentes actualmente descargadas. Las demás solo documentan la consigna. La incorporación de KIT resuelve esta carencia en NMC, al medir temperatura en un rango de 0 a 40 °C.

**Situación del ciclador de la UCN.** El equipo no mide temperatura. Se incorporará mediante un sensor externo, como instrumento añadido al montaje y no integrado al ciclador. Mientras no esté disponible, las celdas medidas en la UCN se integran con `temperatura_consigna_C` poblada y `temperatura_media_C` vacía.

---

## 9. Función de cada modelo y de cada medida de importancia

**Decisión:** se entrenan tres modelos y se calculan dos medidas de importancia. Cada elemento responde una pregunta distinta y ninguno es redundante.

| Elemento | Qué es | Qué responde |
|---|---|---|
| **Regresión lineal múltiple** | Línea base | ¿Aportan los modelos de ensamble sobre una alternativa más simple? Es el contraste de **H1** |
| **Random Forest** | Ensamble por agregación de árboles independientes sobre remuestreos | El ensamble de referencia. Pocos hiperparámetros y baja propensión al sobreajuste, lo que lo hace estable |
| **XGBoost** | Ensamble por potenciación, donde cada árbol corrige el error del anterior | **Control de robustez del hallazgo.** Si entrega el mismo orden de importancia que Random Forest, el resultado no es un artefacto de una familia de algoritmos. Si difiere, esa discrepancia es en sí misma un resultado a reportar |
| **Importancia por permutación** | Se desordena una variable y se mide el deterioro del error | El **orden de importancia comparable entre modelos**. Es la única medida aplicable por igual a la regresión lineal y a los dos ensambles, lo que la hace el instrumento principal para **HC** y **H2** |
| **Valores SHAP** | Atribución de la predicción individual a cada variable | El **signo y la forma** del efecto, no solo su magnitud |

**Por qué SHAP es necesario y no un añadido ornamental.** La hipótesis H2 sostiene que el orden de importancia difiere entre químicas de forma consistente con los mecanismos de degradación dominantes en cada una. La evidencia medida en la sección 7 muestra que el efecto de la temperatura **invierte su signo** entre NMC y LFP.

La importancia por permutación cuantifica cuánto aporta una variable al desempeño predictivo, pero **no informa la dirección del efecto**: indicaría que la temperatura es relevante en ambas químicas, con magnitud comparable, sin revelar la inversión. Los valores SHAP sí la revelan, al mostrar que valores bajos de temperatura desplazan la predicción de SoH a la baja en NMC y al alza en LFP.

Sin SHAP, H2 queda parcialmente contrastada: se establecería que la importancia difiere, pero no que esa diferencia es consistente con los mecanismos, que es lo que la hipótesis afirma.

**Advertencia sobre el alcance de la importancia.** La importancia indica cuánto aporta una variable a la predicción, no por qué lo hace. La atribución causal proviene del diseño experimental de las campañas de origen, no del modelo (Thelen et al., 2024). Por eso el contraste contra los efectos documentados en Sandia, donde temperatura, DoD y C-rate fueron variados deliberadamente, constituye el componente explicativo del trabajo.

---

## 10. Protocolo de validación

**Decisión:** partición **80 % entrenamiento / 20 % validación, agrupada por celda completa**. Validación cruzada agrupada para la selección de hiperparámetros.

**Justificación.** Los registros no son independientes: cada fila es un ciclo de una celda, y los ciclos sucesivos de una misma celda están fuertemente correlacionados. Una partición aleatoria por filas sitúa el ciclo 500 de una celda en entrenamiento y el 501 en validación, de modo que el modelo memoriza la celda en lugar de aprender la relación de degradación. El desempeño así obtenido se infla en un factor cercano a tres (Barua et al., 2026).

**Implementación:** `GroupShuffleSplit` para la partición de validación y `StratifiedGroupKFold` o `GroupKFold` para la validación cruzada, agrupando siempre por identificador de celda.

**Decisión complementaria sobre el nivel de observación.** La unidad de análisis es el par **(celda, ciclo)** y no la celda completa. Una misma celda atraviesa varios tramos de SoH a lo largo de su degradación, de modo que su clase o su tramo es un estado y no una propiedad permanente. Clasificar la celda completa reduciría el conjunto a unos cientos de observaciones, insuficientes para estimar intervalos de confianza fiables tras la partición por celda.

---

## 11. Hallazgos técnicos en los datos

Errores detectados al implementar los lectores. Se documentan porque afectan la reproducibilidad.

| Fuente | Hallazgo | Consecuencia si no se corrige |
|---|---|---|
| **Ampère-Lyon** | `Cycle_Index` y `Test_Time` **se reinician en cada archivo**. Los nombres indican el rango real (`aging0101to0200`) | Los 34 archivos de una celda se apilan sobre los ciclos 1 a 100. La curva de SoH resultante carece de sentido |
| **XJTU** | `relative_time_min` está en **minutos** y se reinicia en cada ciclo | Error de factor 60 en toda variable que integre respecto al tiempo |
| **HUST** y **Tongji** | Corriente en **miliamperios** y capacidad en **miliamperios-hora** | Error de factor 1000 |
| **Ampère-Lyon** | Separador de campo **punto y coma** | El archivo se lee como una única columna |
| **Sandia** | Formato largo: la columna `series` identifica la variable y `value` contiene el número | Requiere pivotar antes de usar |
| **HUST** | Publicada en `.pkl` y no en `.csv`/`.mat` | Formato distinto al documentado en la fuente |
| **XJTU** | Publicada en `.mat` (MATLAB 5.0) y no en `.csv`/`.xlsx`/`.pkl` | Formato distinto al documentado en la fuente |
| **KIT** | RADAR exige aceptar términos en navegador: los endpoints devuelven 401 sin autorización | La descarga no puede automatizarse |

---

## 12. Cambios respecto a versiones anteriores del planteamiento

| Planteamiento anterior | Planteamiento actual | Motivo del cambio |
|---|---|---|
| Clasificación en tres clases de destino como objetivo principal | **Caracterización del orden de importancia de variables por tramo y por química** | El objetivo pasa de producir un clasificador a producir conocimiento sobre qué variables sostienen la estimación. Los modelos operan como instrumento de medición |
| Sandia como núcleo del estudio | **Sandia como contraste de condiciones**; el núcleo pasa a las fuentes con serie temporal | Su API no entrega corriente ni serie temporal, por lo que no puede producir las variables del marco teórico (sección 6) |
| Temperatura excluida como predictora | **Temperatura incluida**, en dos columnas separadas | El argumento de exclusión suponía un modelo único con las seis bases mezcladas. Con entrenamiento separado por química la temperatura varía efectivamente dentro de cada dataset (sección 7) |
| MIT-Stanford, HUST y Tongji descartadas | **Incorporadas** | El descarte suponía una ventana que comenzaba en el 80 %. Con la ventana en 85 % las tres aportan ciclos; Tongji duplica los datos NMC disponibles |
| Excluir solo capacidad de descarga, eficiencia coulómbica y número de ciclo | **Excluir además capacidad de carga y energía de descarga** | Medición de correlación de 0,9998 entre capacidad de carga y de descarga (sección 4) |
| Un único dataset consolidado | **Una tabla unificada y dos vistas derivadas**, NMC y LFP | La tabla unificada satisface el resultado esperado R1 y permite los experimentos E6 y E7, que requieren dejar fuera una fuente completa y no una química |

---

## 13. Pendientes de decisión

| # | Pendiente | De quién depende |
|---|---|---|
| 1 | Rangos de validez de cada variable, para el control de calidad del dato | Investigador del laboratorio |
| 2 | Confirmación de los parámetros de limpieza del SoH sobre una celda de prueba de la UCN | Investigador del laboratorio |
| 3 | Estandarización de la medición de resistencia DC: mismo estado de carga y misma duración de pulso en todas las fuentes | Investigador del laboratorio |
| 4 | Descarga manual de los cinco archivos de KIT desde RADAR | Felipe |
| 5 | Definición de las dos tensiones que delimitan la ventana de `carga_ventana_v_Ah`, por química | Profesor guía |

---

## Referencias de las afirmaciones medidas

Todas las mediciones de este documento se realizaron sobre los conjuntos descargados localmente en `descargas/`, con el código de `proyecto/bateria/`. Las cifras son reproducibles ejecutando `01_cobertura.ipynb`.

Las referencias bibliográficas citadas son las del anteproyecto: Barua et al. (2026), Dubarry y Anseán (2022), Severson et al. (2019), Thelen et al. (2024), Zhang et al. (2023).
