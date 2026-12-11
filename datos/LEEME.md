# El conjunto unificado

`datasetglobal.csv` tiene una fila por ciclo de cada celda, con su tramo ya asignado. Es la salida de
`codigo/datos/construir_datasetglobal.py` más `codigo/datos/integrar_isu.py`.

El archivo trae 105.160 filas. El informe reporta 104.898, que es lo que queda después de descartar
las filas con algún valor faltante en las variables de su química, cuatro en NMC y nueve en LFP.

## Columnas

| Columna | Qué es |
|---|---|
| `quimica` | NMC o LFP |
| `fuente` | laboratorio de origen, ocho en total |
| `formato` | 18650, pouch laboratorio o pouch automotriz |
| `celda` | identificador único de la celda |
| `ciclo` | número de ciclo dentro de esa celda |
| `soh_pct` | estado de salud en porcentaje, la variable a estimar |
| `tramo` | 85 a 70 o 70 a 60 |
| `tramo2` | corte alternativo, usado en las pruebas de sensibilidad |
| `nominal_Ah` | capacidad nominal de la celda |
| `temperatura_tipo` | ambiente controlada o variable |
| `voltaje_medio_descarga_V` | voltaje medio durante la descarga |
| `voltaje_min_V` | voltaje mínimo alcanzado |
| `pendiente_dvdt_media` | pendiente media del voltaje en el tiempo |
| `pendiente_dvdt_max` | pendiente máxima del voltaje en el tiempo |
| `tiempo_fase_cv_s` | duración de la fase de voltaje constante |
| `razon_cv` | razón de la fase de voltaje constante sobre el total |
| `q_cv_frac` | fracción de carga entregada en la fase de voltaje constante |
| `temperatura_C` | temperatura registrada |
| `c_rate_carga` | tasa de carga |

`datasetglobal_conteo.csv` resume celdas y ciclos por fuente y tramo.
`datasetglobal_curvas.csv` trae la curva de capacidad de cada celda, para graficar.

## Los datos crudos

No están aquí, pesan alrededor de 220 GB. Hay que bajarlos de las ocho fuentes originales y dejarlos
en una carpeta `descargas/` en la raíz, con una subcarpeta por fuente. Las referencias con su DOI
están en el capítulo de referencias del informe y en `docs/BASES_CANDIDATAS.md`.
