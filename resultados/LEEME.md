# Resultados

## Tablas

| Archivo | Qué contiene |
|---|---|
| `01_cobertura_con_isu.csv` | celdas y ciclos por fuente, con el desglose bajo 70% |
| `02_validacion_cruzada.csv` | error de cada modelo, quince mediciones cada uno |
| `03_dejar_fuente_fuera.csv` | transferencia, dejando cada una de las ocho fuentes fuera |
| `04_importancia.csv` | importancia por permutación por tramo, con intervalo de confianza |
| `05_estabilidad_orden.csv` | concordancia de orden entre el tramo alto y el bajo |
| `06_aporte_de_isu_por_tramo.csv` | cuánto aporta ISU-ILCC, sobre las mismas celdas |
| `07_valor_negocio.csv` | celdas mal clasificadas según cómo se decide |
| `07b_valor_negocio_por_umbral.csv` | lo mismo, barriendo el umbral de decisión |
| `08_error_celda_nueva_por_fuente.csv` | error por fuente en celda nueva del mismo laboratorio |
| `09_cuantas_celdas_hacen_falta.csv` | cuánto baja el error al recalibrar con N celdas propias |
| `10_correlacion_con_soh_dentro_de_celda.csv` | correlación de cada variable dentro de cada celda |
| `11_predicciones_fuera_de_muestra.csv` | la predicción de cada ciclo, para rehacer cualquier gráfico |
| `12_importancia_por_grupos.csv` | importancia agrupada por familia de variable |
| `13_vs_18650_pouch.csv` | comparación entre formato cilíndrico y pouch |
| `14_valor_combinado.csv` | efecto de operar entre 20% y 80% más decidir bien el destino |

`RESUMEN.txt`, `RESUMEN_NEGOCIO.txt` y `RESUMEN_FORMATOS.txt` son la salida cruda de las corridas.

## Figuras

Las del capítulo V son los resultados del entrenamiento, las del VI la herramienta de decisión y las
del VII el sustento de segunda vida. Se regeneran con los guiones de `codigo/figuras/`.
