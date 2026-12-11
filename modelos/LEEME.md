# Los modelos finales

Un modelo por química, entrenado sobre todas las celdas de las ocho fuentes dentro de la ventana de
85% a 60%. Son los que usa `herramienta/estimar_soh.py`.

| Archivo | Química | Error en celda nueva del mismo laboratorio |
|---|---|---|
| `modelo_final_NMC.joblib` | NMC | 2,53 puntos de estado de salud |
| `modelo_final_LFP.joblib` | LFP | 2,27 puntos de estado de salud |

Se cargan con `joblib.load`. Esperan las variables en el orden en que las deja
`codigo/datos/construir_datasetglobal.py`, que son cuatro en NMC y nueve en LFP.

**Antes de usarlos.** Estos modelos no sirven con celdas de un proveedor que no estuvo en el
entrenamiento, está medido y en seis de ocho casos estiman peor que decir el promedio del tramo. Para
celdas propias hay que recalibrar con `herramienta/recalibrar.py`, que con 20 celdas ya baja el error
por debajo de 1,7 puntos.
