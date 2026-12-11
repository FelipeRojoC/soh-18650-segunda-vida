# -*- coding: utf-8 -*-
"""Genera la tabla de la seccion 1 de PROTOCOLO_NORMALIZACION.md.

QUE MIDE Y PARA QUE
-------------------
Pregunta si una variable significa lo mismo en dos celdas distintas. Para eso
calcula la correlacion de orden de Spearman entre cada variable y el SoH de
dos maneras.

  rho_juntas  : con todas las filas de la quimica juntas
  rho_dentro  : celda por celda, y despues la mediana de esas correlaciones

Si la variable significara lo mismo en todas las celdas, los dos numeros
serian parecidos. La diferencia `pierde_al_juntar` es cuanta senal se destruye
al mezclar celdas, y es lo que la normalizacion tiene que recuperar.

Un valor NEGATIVO de `pierde_al_juntar` es la senal contraria y es una alerta.
Significa que la variable se ve informativa solo al juntar celdas, o sea que
es un factor de confusion y no un sintoma de degradacion.

Se usa Spearman y no Pearson porque no supone relacion lineal, y mediana y no
promedio porque una celda con pocos ciclos no debe arrastrar el resultado.

Solo entran ciclos DENTRO de la ventana 85 a 60 % de SoH, que es el alcance
del trabajo, y solo celdas con al menos 15 ciclos y mas de 2 valores
distintos de la variable, porque con menos la correlacion no es interpretable.

Para correrlo:
    python3 proyecto/medir_normalizacion.py
Salida: proyecto/salida_pouch/normalizacion_dentro_vs_juntas.csv y la tabla en pantalla.
"""
import os, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
SALIDA = f"{RAIZ}/proyecto/salida_pouch"
os.makedirs(SALIDA, exist_ok=True)

MIN_CICLOS, MIN_DISTINTOS = 15, 2
VENTANA = (60.0, 85.0)

VARIABLES = ["voltaje_medio_descarga_V", "voltaje_min_V", "tiempo_fase_cv_s", "razon_cv",
             "pendiente_dvdt_media", "pendiente_dvdt_max", "temperatura_C",
             "temperatura_media_C", "c_rate_carga", "q_cv_frac", "dvdq_norm"]

CONJUNTOS = {
    "NMC":     f"{RAIZ}/salida_notebook/dataset_NMC_extendido_estandarizado.csv",
    "LFP":     f"{RAIZ}/salida_notebook/dataset_LFP_extendido_estandarizado.csv",
    "LG-E71A": f"{RAIZ}/proyecto/salida_pouch/ciclos_lg/LG_E71A_todas.csv",
}


def medir(d, nombre):
    d = d[d["soh_pct"].notna() & (d["soh_pct"] >= VENTANA[0]) & (d["soh_pct"] <= VENTANA[1])]
    filas = []
    for v in [c for c in VARIABLES if c in d.columns]:
        dentro = []
        for _, g in d.groupby("celda"):
            g = g.dropna(subset=[v, "soh_pct"])
            if len(g) >= MIN_CICLOS and g[v].nunique() > MIN_DISTINTOS:
                dentro.append(g[v].corr(g["soh_pct"], method="spearman"))
        rj = d[v].corr(d["soh_pct"], method="spearman") if d[v].nunique() > 1 else np.nan
        rd = float(np.nanmedian(dentro)) if dentro else np.nan
        filas.append(dict(conjunto=nombre, variable=v, rho_juntas=rj, rho_dentro=rd,
                          celdas_medidas=len(dentro),
                          pierde_al_juntar=abs(rd) - abs(rj) if np.isfinite(rd) and np.isfinite(rj) else np.nan,
                          alerta_confusion=bool(np.isfinite(rd) and np.isfinite(rj) and abs(rd) - abs(rj) < -0.2)))
    t = pd.DataFrame(filas)
    print(f"\n===== {nombre}  ({d['celda'].nunique()} celdas, {len(d)} ciclos en ventana, "
          f"fuentes {sorted(d['fuente'].unique())}) =====")
    print(t.drop(columns=["conjunto"]).round(3).sort_values("pierde_al_juntar", ascending=False).to_string(index=False))
    av = t[t["alerta_confusion"]]
    if len(av):
        print("  ALERTA, factores de confusion, se ven informativos solo al juntar celdas:",
              ", ".join(av["variable"]))
    return t


if __name__ == "__main__":
    todo = []
    for nombre, ruta in CONJUNTOS.items():
        if not os.path.exists(ruta):
            print(f"\n[falta] {nombre}: no existe {ruta}"); continue
        todo.append(medir(pd.read_csv(ruta), nombre))
    if todo:
        g = pd.concat(todo, ignore_index=True)
        g.to_csv(f"{SALIDA}/normalizacion_dentro_vs_juntas.csv", index=False)
        print(f"\nguardado en {SALIDA}/normalizacion_dentro_vs_juntas.csv")
