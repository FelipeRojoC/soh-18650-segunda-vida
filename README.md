# Estimación del estado de salud de celdas 18650 para segunda vida

Estima cuánta capacidad le queda a una celda de ion-litio retirada de servicio a partir de **un solo
ciclo de carga y descarga**, y recomienda su destino de reutilización. El error es de 2,3 a 2,5
puntos de estado de salud, frente a los 4,9 a 6,8 puntos de la práctica habitual de asumir el
promedio del lote.

Entrenado sobre **526 celdas y 104.898 ciclos de ocho laboratorios públicos**. Usa solo las señales
que ya registra cualquier sistema de gestión de batería, que son voltaje, corriente, tiempo y
temperatura.

Proyecto Capstone de Ingeniería en Computación e Informática, Universidad Católica del Norte,
desarrollado en el Centro Lithium I+D+i, Antofagasta, Chile, segundo semestre de 2026.

---

## El problema

Una celda retirada de un pack conserva típicamente entre el 60% y el 85% de su capacidad original.
Saber cuánto exactamente exige un ensayo completo de capacidad, que toma horas por celda. Con lotes
de cientos de celdas, el laboratorio no puede ensayarlas todas, así que necesita una forma rápida de
separar las que valen la pena de las que van directo a reciclaje.

![Recorrido de la capacidad y el codo de la curva](resultados/figuras/Figura_7_1_recorrido_y_codo.png)

La ventana de estudio es la franja de 85% a 60%, que es donde vive una celda de segunda vida. El
codo de la curva, donde la degradación se acelera, queda **fuera** de esa ventana, en 90% de estado
de salud en NMC y 92% en LFP.

El estado de salud se define como

```
SoH = Q_descargada / (Q_nominal × DoD) × 100
```

Dividir por la profundidad de descarga importa porque las fuentes no descargan la celda por igual.
Ampère-Lyon, por ejemplo, descarga 17 de sus 20 celdas solo al 70%.

---

## Instalación

Requiere Python 3.11 o superior. El entorno congelado del trabajo es Python 3.14.6 sobre macOS.

```bash
git clone https://github.com/FelipeRojoC/soh-18650-segunda-vida.git
cd soh-18650-segunda-vida
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Para comprobar que quedó bien instalado

```bash
python3 herramienta/estimar_soh.py --demo
```

Debería estimar 78,3% sobre una celda real cuyo valor de laboratorio es 78,4%.

---

## Las herramientas

Dos programas de línea de comandos pensados para el equipo del laboratorio. No hace falta saber nada
del modelo para usarlos.

### 1. Estimar una celda

```bash
python3 herramienta/estimar_soh.py --archivo ciclo.csv --quimica NMC --nominal 2.0
```

Lee el archivo que exporta el ciclador después de un ciclo de carga y descarga, calcula las
variables, y entrega el estado de salud estimado, su margen de confianza y el destino sugerido.

```
==============================================================
  ESTADO DE SALUD ESTIMADO      78.3 %
  Margen, 9 de cada 10 casos   entre 74.1 y 82.5 %
  Destino sugerido             Apta para segunda vida, operar entre 20% y 80%
  Regla en LFP                 apta desde 74.0, reciclaje bajo 65.5
==============================================================
```

| Argumento | Qué es | Por omisión |
|---|---|---|
| `--archivo` | CSV exportado por el ciclador, un ciclo | obligatorio |
| `--quimica` | `NMC` o `LFP` | obligatorio |
| `--nominal` | capacidad nominal de placa, en Ah | obligatorio |
| `--col-tiempo` | nombre de la columna de tiempo | `t_s` |
| `--col-voltaje` | nombre de la columna de voltaje | `V` |
| `--col-corriente` | nombre de la columna de corriente | `I_A` |
| `--temperatura` | temperatura del ensayo, en °C | obligatoria en LFP si no hay columna |
| `--col-temperatura` | nombre de la columna de temperatura, en °C | alternativa a la anterior |
| `--modelo` | modelo propio hecho con `recalibrar.py` | el modelo entregado |
| `--demo` | corre un ejemplo con una celda real | |

Si el ciclador nombra las columnas distinto

```bash
python3 herramienta/estimar_soh.py --archivo c.csv --quimica LFP --nominal 1.1 --temperatura 25 \
  --col-tiempo "Test_Time" --col-voltaje "Voltage" --col-corriente "Current"
```

Con celdas **LFP** hay que indicar también la temperatura del ensayo, porque ese modelo la usa. Se
entrega con `--temperatura 25`, que es la consigna de la cámara o la temperatura de la sala, o con
`--col-temperatura "Aux_Temp"` si el ciclador la registró en una columna. El modelo se entrenó entre
25 y 50 °C y avisa si el valor queda fuera. Con NMC no hace falta.

El destino sale de comparar el SoH estimado con dos umbrales por química.

| Química | Apta para segunda vida | Ensayo completo antes de decidir | Reciclaje |
|---|---|---|---|
| NMC | desde 72,0% | entre 64,5% y 72,0% | bajo 64,5% |
| LFP | desde 74,0% | entre 65,5% y 74,0% | bajo 65,5% |

No están en el 70% redondo porque dejan margen para el error del modelo. Entre las celdas 18650 no
vistas con una estimación junto al umbral de aceptación, el 99% tenía un SoH real de 70% o más. En
formato pouch la regla no está validada.

**Lo que no hace.** No certifica la celda. El margen es de 2,6 puntos en NMC y 4,2 en LFP, así que
una celda estimada en 72 puede estar en 68. Sirve para decidir a qué celda se le hace el ensayo
completo, no para reemplazarlo.

### 2. Recalibrar con celdas propias

Hay dos formas de entregarle los datos.

**Con los archivos del ciclador**, que es la más simple. Se arma una lista con una fila por archivo,
donde cada archivo es un ciclo completo de carga y descarga. En LFP se agrega la columna temperatura.

```
archivo,celda,temperatura
celda01_ciclo001.csv,01,25
celda01_ciclo050.csv,01,25
celda02_ciclo001.csv,02,25
```

```bash
python3 herramienta/recalibrar.py --lista mis_ciclos.csv --quimica NMC --nominal 2.0
```

El programa calcula las variables y el SoH de cada ciclo. Acepta las mismas opciones `--col-...` que
`estimar_soh.py`.

**Con las variables ya calculadas**, un CSV por celda.

```bash
python3 herramienta/recalibrar.py --carpeta mis_celdas --quimica NMC
```

Entrena un modelo con las celdas del laboratorio, mide su error en celdas que no participaron y lo
guarda junto con su margen y sus propios umbrales de decisión. Después se usa así.

```bash
python3 herramienta/estimar_soh.py --archivo ciclo.csv --quimica NMC --nominal 2.0 --modelo mis_celdas/modelo_propio_NMC.joblib
```

Abre solo modelos hechos por tu laboratorio, porque un archivo `.joblib` ajeno puede ejecutar código.

**Cuántas mediciones por celda.** Cada celda tiene que medirse varias veces mientras se degrada entre
85% y 60%. Con 20 celdas, medidas repartidas en ese recorrido y seis laboratorios (12 celdas en
Ampère-Lyon), el error fue el siguiente.

| Mediciones por celda | Error | Qué permite |
|---|---|---|
| 2 | 2,6 a 7,0 | no alcanza |
| 5 | 1,9 a 3,5 | empieza a servir |
| **10** | **1,9 a 3,0** | **casi lo mismo que con todas** |

Medir cada celda una sola vez no sirve para recalibrar.

| Argumento | Qué es | Por omisión |
|---|---|---|
| `--lista` | CSV con las columnas archivo y celda | una de las dos |
| `--carpeta` | carpeta con un CSV por celda | una de las dos |
| `--nominal` | capacidad nominal en Ah | obligatorio con `--lista` |
| `--quimica` | `NMC` o `LFP` | obligatorio |
| `--salida` | dónde guardar el modelo | junto a los datos, `modelo_propio_<quimica>.joblib` |

**Este paso no es opcional si las celdas vienen de un proveedor nuevo.** Está medido y explicado en
los límites, más abajo.

Detalle completo en [`herramienta/LEEME.md`](herramienta/LEEME.md).

---

## El árbol de decisión

Lo que la herramienta traduce en una recomendación. Entra una celda con la curva de su primer uso, y
sale el régimen con que conviene operarla y cuántos años rinde en él.

![Árbol de decisión](resultados/figuras/Figura_6_1_arbol_de_decision.png)

El primer nivel usa dos umbrales de estado de salud, que son 72,0% y 64,5% en NMC y 74,0% y 65,5% en
LFP. El segundo mira cómo se degradó la celda en su primer uso. En celdas 18650, los umbrales
resuelven el **97,2% de los ciclos en NMC y el 79,5% en LFP** sin necesidad de un ensayo adicional.

La figura todavía muestra 73,0% para LFP. Ese valor da una confianza de 95% y el de 74,0%, que es el
que usa la herramienta, da 99%.

Los umbrales dejan margen de error del modelo, por eso no están en el 70% redondo.

---

## Resultados

### Cuánto se acierta

Error de estimación en una celda nueva del mismo laboratorio, en puntos de estado de salud, dentro
de la ventana de 85% a 60%. Menos es mejor.

![Error por modelo](resultados/figuras/Figura_5_1_error_por_modelo.png)

| Modelo | NMC | LFP |
|---|---|---|
| Línea base, el promedio del tramo | 4,94 | 6,83 |
| Random Forest | 2,51 | 2,54 |
| XGBoost | **2,53** | **2,27** |

### Qué pesa en cada tramo

La importancia se mide por permutación, separando el tramo de 85% a 70% del de 70% a 60%. Más largo
quiere decir que esa variable pesa más en la degradación.

![Importancia por tramo](resultados/figuras/Figura_5_4_importancia_por_tramo.png)

En NMC manda el voltaje medio de descarga y en LFP la pendiente máxima del voltaje. El orden de las
variables se mantiene al cruzar el 70%, con una concordancia de Spearman de +0,80 en NMC y +0,93 en
LFP. Eso significa que la ventana se comporta como **una sola etapa de degradación y no como dos**,
lo que corrige el supuesto con que se formuló el proyecto.

### El valor de decidir bien

Celdas enviadas al destino equivocado, en porcentaje. Menos es mejor.

![Caso de negocio](resultados/figuras/Figura_5_8_caso_de_negocio.png)

| Química | Sin medir | Con el historial de la ficha | Con la herramienta |
|---|---|---|---|
| NMC | 18,23% | 9,79% | **6,77%** |
| LFP | 26,13% | 12,53% | **7,55%** |

Operar la celda entre el 20% y el 80% de carga multiplica sus años de servicio por 3,4. Decidir
mejor su destino aporta un 14% adicional sobre eso.

![Valor combinado](resultados/figuras/Figura_7_4_valor_combinado.png)

---

## Límites declarados

Conviene leer esto antes de usar nada de este repositorio en producción.

### No transfiere a un laboratorio no visto

Al dejar una fuente completa fuera del entrenamiento, el modelo le gana a la línea base en **2 de 8
casos**.

![Dejar un laboratorio fuera](resultados/figuras/Figura_5_6_dejar_laboratorio_fuera.png)

Por eso la recalibración es parte del flujo y no un extra. Con 20 celdas propias el error baja a
1,42 en Tongji y 1,63 en XJTU.

![Cuántas celdas hacen falta para recalibrar](resultados/figuras/Figura_5_7_celdas_para_recalibrar.png)

### Los otros tres

1. **Solo celda cilíndrica 18650.** En formato pouch el error se cuadruplica.
2. **El codo de la curva queda fuera de la ventana**, en 90% de estado de salud en NMC y 92% en LFP.
   La división en tramos es una convención práctica y no un cambio físico de régimen.
3. **Las ocho fuentes son públicas.** No se usaron datos del ciclador de la UCN.

---

## De dónde sale todo esto

El conjunto unificado se arma con esta tubería, que está en
`notebooks/ETL_CP_FelipeRojo.ipynb` y en el paquete `codigo/bateria/`.

![Tubería de la ETL](resultados/figuras/Figura_4_1_pipeline_ETL.png)

Cada figura y cada tabla del repositorio tiene su guion, todos verificados contra el archivo que
escriben.

**Las figuras**

| Figura | La genera |
|---|---|
| `Figura_4_1_pipeline_ETL` | `codigo/figuras/generar_figura_4_1.py` |
| `Figura_5_1` a `Figura_5_9`, `Figura_7_2`, `Figura_7_3` | `codigo/figuras/figuras_informe_final.py` |
| `Figura_6_1_arbol_de_decision` | `codigo/figuras/figura_arbol_vertical.py` |
| `Figura_7_1_recorrido_y_codo` | `codigo/figuras/figura_7_1_recorrido.py` |
| `Figura_7_4_valor_combinado` | `codigo/figuras/figura_7_4_valor_combinado.py` |

El guion del árbol produce hoy una versión ampliada de la figura que está arriba, con el lazo de
reingreso y las cajas de explicación. La que muestra este README es la que entró al informe.

**Las tablas**

| Tabla | La genera |
|---|---|
| `01` a `05` | `codigo/datos/integrar_isu.py` |
| `06`, `08`, `09` | `codigo/figuras/figuras_informe_final.py` |
| `07` y `07b` | `codigo/analisis/valor_negocio_v2.py` |
| `10` | `codigo/figuras/figura_variables_v2.py` |
| `12` | `codigo/analisis/importancia_por_grupos_v2.py` |
| `13` | `codigo/analisis/vs_18650_pouch.py` |
| `14` | `codigo/figuras/figura_7_4_valor_combinado.py` |

Las diecisiete figuras están en [`resultados/figuras/`](resultados/figuras) y las catorce tablas en
[`resultados/tablas/`](resultados/tablas), con su diccionario en
[`resultados/LEEME.md`](resultados/LEEME.md).

---

## Estructura del repositorio

```
notebooks/      Los cuadernos del trabajo, en orden de ejecución
codigo/
  bateria/      Paquete con lectores por fuente, cálculo de SoH y configuración
  datos/        Construcción del conjunto unificado e integración de cada fuente
  analisis/     Entrenamiento, importancia por permutación, codo, valor de negocio
  figuras/      Los guiones que generan cada figura
herramienta/    Los dos programas entregados al laboratorio
datos/          El conjunto unificado, datasetglobal.csv
modelos/        Los dos modelos finales, uno por química
resultados/     Catorce tablas de resultados y diecisiete figuras
docs/           Protocolos, decisiones de método y justificaciones
informe/        Póster del proyecto
```

---

## El conjunto de datos

[`datos/datasetglobal.csv`](datos/datasetglobal.csv) tiene una fila por ciclo, con su tramo ya
asignado. Ninguna celda aparece a la vez en entrenamiento y en evaluación.

| Fuente | Química | Formato | Celdas | Ciclos |
|---|---|---|---|---|
| ISU-ILCC | NMC | pouch laboratorio | 162 | 1.681 |
| MIT-Stanford | LFP | 18650 | 130 | 6.914 |
| HUST | LFP | 18650 | 77 | 33.037 |
| Tongji | NMC | 18650 | 51 | 18.357 |
| UConn-ILCC | NMC | 18650 | 44 | 839 |
| XJTU | NMC | 18650 | 39 | 2.125 |
| Ampère-Lyon | LFP | 18650 | 20 | 41.113 |
| LG-E71A | NMC | pouch automotriz | 3 | 832 |
| **Total** | | | **526** | **104.898** |

Las dos fuentes pouch entraron por recomendación del equipo del laboratorio, para medir cuánto se
pierde al salir del formato cilíndrico. Una novena fuente, Sandia con 62 celdas, se usó solo como
contraste y no forma parte del conjunto.

NMC usa cuatro variables y LFP las nueve. NMC pierde el voltaje mínimo porque ISU-ILCC corta la
descarga en 3,000 V mientras las otras cuatro fuentes NMC cortan en 2,500 V, de modo que esa variable
pasaría a ser un identificador de la fuente en lugar de una señal de degradación.

Los datos crudos de las ocho fuentes **no están aquí**, porque pesan alrededor de 220 GB. Las
referencias completas con su DOI están en el informe y en
[`docs/BASES_CANDIDATAS.md`](docs/BASES_CANDIDATAS.md). El diccionario de columnas está en
[`datos/LEEME.md`](datos/LEEME.md).

---

## Reproducir el trabajo completo

Para repetir el entrenamiento y el análisis **sin rehacer la extracción**, que es el caso habitual,
basta con `datos/datasetglobal.csv`, que ya trae todo calculado. Se ejecuta
`notebooks/Entrenamiento_CP_FelipeRojo.ipynb`.

Para rehacerlo desde cero hay que descargar los datos crudos de las ocho fuentes, dejarlos en una
carpeta `descargas/` con una subcarpeta por fuente, y ejecutar los cuadernos en este orden.

| Orden | Cuaderno | Qué hace |
|---|---|---|
| 1 | `notebooks/ETL_CP_FelipeRojo.ipynb` | lee las ocho fuentes, calcula variables y arma el conjunto |
| 2 | `notebooks/01_cobertura.ipynb` | mide cobertura por fuente y por tramo |
| 3 | `notebooks/Entrenamiento_CP_FelipeRojo.ipynb` | entrena, valida e informa importancia |
| 4 | `notebooks/Contraste_Sandia_CP_FelipeRojo.ipynb` | contrasta con la novena fuente |

> **Aviso.** Dieciséis archivos entre cuadernos y guiones traen escrita la ruta absoluta de la
> máquina donde se desarrolló el trabajo, que empieza en `/Users/felipoto/Desktop/BASE DE DATOS/`.
> Hay que cambiarla por la ruta local antes de ejecutarlos. Las dos herramientas de `herramienta/`
> no tienen ese problema, funcionan desde cualquier carpeta.

---

## Equipo

| | |
|---|---|
| Felipe Ignacio Rojo Cortés | Estudiante, autor del proyecto |
| Dr. Víctor Flores Fonseca | Profesor guía |
| Mg. Ítalo Donoso | Profesor guía |
| Dr. Jaime Chacana Olivares | Guía de la empresa |
| Mg. Nicolás Araya | Investigador del Centro Lithium I+D+i |

---

## Licencia

Los datos originales pertenecen a sus autores y se rigen por la licencia de cada fuente. El código y
los resultados de este repositorio son parte de un trabajo académico de titulación de la Universidad
Católica del Norte.
