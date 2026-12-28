# Herramienta de estimación de estado de salud

Dos programas para el equipo del laboratorio. No necesitan saber nada del modelo para usarlos.

## 1. Estimar una celda

```
python3 herramienta/estimar_soh.py --demo
```

Corre un ejemplo con datos reales para ver qué entrega. Para usarlo de verdad

```
python3 herramienta/estimar_soh.py --archivo ciclo.csv --quimica NMC --nominal 2.0
```

Lee el archivo que exporta el ciclador después de **un** ciclo de carga y descarga, calcula las
variables, y entrega el estado de salud estimado, su margen y el destino sugerido.

Si las columnas del ciclador se llaman distinto

```
python3 herramienta/estimar_soh.py --archivo c.csv --quimica LFP --nominal 1.1 --temperatura 25 --col-tiempo "Test_Time" --col-voltaje "Voltage" --col-corriente "Current"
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

## 2. Recalibrar con celdas propias

El modelo entregado **no sirve con celdas de un proveedor que no estuvo en el entrenamiento**. Está
medido, en seis de ocho casos estima peor que decir el promedio.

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

**Cuántas celdas hacen falta**, medido en seis laboratorios distintos.

| Celdas caracterizadas | Error | Qué permite |
|---|---|---|
| 3 | 2,3 a 4,8 | no alcanza |
| 8 | 2,0 a 3,8 | empieza a servir |
| **12** | **1,6 a 3,2** | **ya sirve para decidir destino** |
| 20 | 1,4 a 2,9 | equivale al modelo del proyecto |
| 30 | la mejora se aplana | no vale la pena seguir |
