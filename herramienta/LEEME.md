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

**Lo que no hace.** No certifica la celda. El margen es de 2,6 puntos en NMC y 4,2 en LFP, así que
una celda estimada en 72 puede estar en 68. Sirve para decidir a qué celda se le hace el ensayo
completo, no para reemplazarlo.

## 2. Recalibrar con celdas propias

El modelo entregado **no sirve con celdas de un proveedor que no estuvo en el entrenamiento**. Está
medido, en seis de ocho casos estima peor que decir el promedio.

```
python3 herramienta/recalibrar.py --carpeta mis_celdas --quimica NMC
```

Entrena un modelo con las celdas del laboratorio, mide su error con validación cruzada y lo guarda.

**Cuántas celdas hacen falta**, medido en seis laboratorios distintos.

| Celdas caracterizadas | Error | Qué permite |
|---|---|---|
| 3 | 2,3 a 4,8 | no alcanza |
| 8 | 2,0 a 3,8 | empieza a servir |
| **12** | **1,6 a 3,2** | **ya sirve para decidir destino** |
| 20 | 1,4 a 2,9 | equivale al modelo del proyecto |
| 30 | la mejora se aplana | no vale la pena seguir |
