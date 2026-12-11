# -*- coding: utf-8 -*-
"""Mide que aporta la herramienta frente a decidir sin ella.

LA PREGUNTA DE NEGOCIO
----------------------
Llega un lote de celdas retiradas. Hay que decidir cual sirve para que. Hoy
esa decision se toma con lo unico que viene en la ficha del equipo retirado,
el numero de ciclos y a veces la temperatura de operacion. La herramienta
propone decidirla con una caracterizacion corta de la propia celda.

QUE SE COMPARA, los tres sobre las MISMAS celdas de prueba
  1. Decidir a ciegas          predecir siempre el promedio del lote
  2. Decidir por el historial  numero de ciclos, quimica y temperatura
  3. Decidir con la herramienta  las nueve variables de un ciclo medido

Y se mide de dos formas
  a. Error en puntos de SoH
  b. Porcentaje de celdas mal clasificadas, PARA CADA UMBRAL POSIBLE, para no
     tener que fijar el umbral de antemano. El umbral lo elige el negocio.

Dos errores que no cuestan lo mismo
  ACEPTAR DE MAS   instalar una celda que no daba el umbral. Falla en servicio
  RECHAZAR DE MAS  descartar una celda que si lo daba. Se pierde valor util

Para correrlo:
    python3 proyecto/valor_negocio.py
Salida: salida_notebook/valor_negocio.csv y la tabla en pantalla.
"""
import warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor
from sklearn.ensemble import RandomForestRegressor

warnings.filterwarnings("ignore")
RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
SAL = f"{RAIZ}/salida_notebook"
SEMILLA = 40

NUEVE = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
         "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac",
         "temperatura_C", "c_rate_carga"]
HISTORIAL = ["ciclo", "temperatura_C"]          # lo que trae la ficha del equipo retirado


def rmse(a, b):
    return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))


def modelo(quim):
    if quim == "NMC":
        return Pipeline([("imp", SimpleImputer(strategy="median")),
                         ("m", RandomForestRegressor(n_estimators=300, min_samples_leaf=5,
                                                     n_jobs=-1, random_state=SEMILLA))])
    return XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.08, subsample=0.8,
                        colsample_bytree=0.8, n_jobs=-1, random_state=SEMILLA)


def correr(quim, d):
    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=SEMILLA)
    i, j = next(gss.split(d, groups=d["celda"]))
    tr, te = d.iloc[i], d.iloc[j]
    y = te["soh_pct"].to_numpy()

    pred = {"A ciegas": np.full(len(te), tr["soh_pct"].mean())}
    for nom, cols in [("Por el historial", HISTORIAL), ("Con la herramienta", NUEVE)]:
        m = modelo(quim)
        m.fit(tr[cols], tr["soh_pct"])
        pred[nom] = m.predict(te[cols])

    fil = []
    for nom, p in pred.items():
        # porcentaje mal clasificado para cada umbral, promediando sobre umbrales
        mal, acep, rech = [], [], []
        for u in np.arange(62.5, 83.5, 0.5):
            real_ok, est_ok = y >= u, p >= u
            mal.append(100 * np.mean(real_ok != est_ok))
            acep.append(100 * np.mean(est_ok & ~real_ok))     # acepta de mas
            rech.append(100 * np.mean(~est_ok & real_ok))     # rechaza de mas
        fil.append(dict(quimica=quim, criterio=nom, rmse=round(rmse(y, p), 2),
                        mal_clasificadas_pct=round(float(np.mean(mal)), 1),
                        acepta_de_mas_pct=round(float(np.mean(acep)), 1),
                        rechaza_de_mas_pct=round(float(np.mean(rech)), 1)))
    return pd.DataFrame(fil), te, pred


if __name__ == "__main__":
    d = pd.read_csv(f"{SAL}/datasetglobal.csv")
    todo, detalle = [], {}
    for quim in ["NMC", "LFP"]:
        t, te, pred = correr(quim, d[d["quimica"] == quim].copy())
        todo.append(t)
        detalle[quim] = (te, pred)
        print(f"\n===== {quim}  -  {te['celda'].nunique()} celdas de prueba, {len(te)} ciclos =====")
        print(t.drop(columns=["quimica"]).to_string(index=False))
    g = pd.concat(todo, ignore_index=True)
    g.to_csv(f"{SAL}/valor_negocio.csv", index=False)

    print("\n--- cuanto mejor es la herramienta que el historial ---")
    for quim in ["NMC", "LFP"]:
        a = g[(g.quimica == quim) & (g.criterio == "Por el historial")].iloc[0]
        b = g[(g.quimica == quim) & (g.criterio == "Con la herramienta")].iloc[0]
        print(f"  {quim}   error {a.rmse} -> {b.rmse} puntos  ({a.rmse/b.rmse:.1f} veces mejor)   "
              f"mal clasificadas {a.mal_clasificadas_pct}% -> {b.mal_clasificadas_pct}%")
    np.save(f"{SAL}/_valor_negocio_detalle.npy",
            {k: (v[0][["soh_pct"]].to_numpy().ravel(), v[1]) for k, v in detalle.items()},
            allow_pickle=True)
    print(f"\nguardado en {SAL}/valor_negocio.csv")
