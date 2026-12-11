# -*- coding: utf-8 -*-
"""Prueba si se puede entrenar con datasetglobal, con los tres modelos del proyecto.

NO es el entrenamiento definitivo ni reemplaza al notebook. Es una prueba para
saber si la tabla sirve, con los hiperparametros por omision y sin busqueda.

QUE HACE
  1. Carga datasetglobal y entrena por quimica, NMC y LFP por separado.
  2. Parte 80/20 POR CELDA COMPLETA, nunca por filas, porque los ciclos de una
     misma celda se parecen entre si y partir por filas infla el resultado.
  3. Compara contra una linea base que predice siempre el promedio. Si un
     modelo no le gana a eso, no esta aprendiendo nada.
  4. Reporta el error por tramo y por fuente, que es donde se ve si el modelo
     funciona parejo o solo en la parte facil.
  5. Corre la prueba de dejar una fuente fuera, que es la que dice si el
     modelo sirve para un laboratorio que no vio nunca.

El error se reporta en PUNTOS DE SoH. Un RMSE de 2 quiere decir que la
estimacion se equivoca tipicamente en 2 puntos, por ejemplo decir 78 cuando
era 80.

Para correrlo:
    python3 proyecto/prueba_entrenamiento_global.py
"""
import warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
from xgboost import XGBRegressor

warnings.filterwarnings("ignore")
RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
SAL = f"{RAIZ}/salida_notebook"
SEMILLA = 40

NUEVE = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
         "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac",
         "temperatura_C", "c_rate_carga"]


def rmse(a, b):
    return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))


def modelos():
    imp = lambda: SimpleImputer(strategy="median")
    return {
        "Regresion lineal": Pipeline([("imp", imp()), ("esc", StandardScaler()),
                                      ("m", LinearRegression())]),
        "Random Forest": Pipeline([("imp", imp()),
                                   ("m", RandomForestRegressor(n_estimators=300, min_samples_leaf=5,
                                                               n_jobs=-1, random_state=SEMILLA))]),
        "XGBoost": XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.08,
                                subsample=0.8, colsample_bytree=0.8, n_jobs=-1,
                                random_state=SEMILLA),
    }


def partir(d):
    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=SEMILLA)
    i, j = next(gss.split(d, groups=d["celda"]))
    return d.iloc[i], d.iloc[j]


def evaluar(quim, d):
    tr, te = partir(d)
    print(f"\n{'='*78}\n{quim}   entrena {tr['celda'].nunique()} celdas / {len(tr)} ciclos"
          f"   prueba {te['celda'].nunique()} celdas / {len(te)} ciclos")
    cruce = set(tr["celda"]) & set(te["celda"])
    assert not cruce, f"FUGA, celdas en los dos lados: {cruce}"
    print("   control de fuga, ninguna celda esta en los dos lados   OK")
    Xtr, ytr = tr[NUEVE], tr["soh_pct"]
    Xte, yte = te[NUEVE], te["soh_pct"]

    base = np.full(len(yte), ytr.mean())
    fil = [dict(modelo="Linea base (promedio)", rmse=rmse(yte, base),
                mae=mean_absolute_error(yte, base), r2=r2_score(yte, base))]
    preds = {}
    for nom, m in modelos().items():
        m.fit(Xtr, ytr)
        p = m.predict(Xte)
        preds[nom] = p
        fil.append(dict(modelo=nom, rmse=rmse(yte, p), mae=mean_absolute_error(yte, p),
                        r2=r2_score(yte, p)))
    t = pd.DataFrame(fil).set_index("modelo").round(3)
    t["veces_mejor_que_base"] = (t.loc["Linea base (promedio)", "rmse"] / t["rmse"]).round(2)
    print("\n   error en el conjunto de prueba, en puntos de SoH")
    print(t.to_string())

    mejor = t.drop(index="Linea base (promedio)")["rmse"].idxmin()
    te = te.copy(); te["pred"] = preds[mejor]
    print(f"\n   desglose del mejor modelo, {mejor}")
    for col in ["tramo", "fuente"]:
        r = te.groupby(col, observed=True).apply(
            lambda g: pd.Series({"celdas": g["celda"].nunique(), "ciclos": len(g),
                                 "rmse": rmse(g["soh_pct"], g["pred"])})).round(2)
        print(f"\n   por {col}")
        print("   " + r.to_string().replace("\n", "\n   "))
    return t


def dejar_fuera(quim, d):
    """Entrena sin una fuente y mide sobre ella. Es la prueba de generalidad."""
    print(f"\n   dejar una fuente fuera, {quim}")
    fil = []
    for fu in sorted(d["fuente"].unique()):
        tr, te = d[d["fuente"] != fu], d[d["fuente"] == fu]
        if tr["celda"].nunique() < 10 or len(te) < 50:
            fil.append(dict(fuente_fuera=fu, celdas=te["celda"].nunique(), ciclos=len(te),
                            rmse=np.nan, nota="muy pocos datos")); continue
        m = modelos()["XGBoost"]
        m.fit(tr[NUEVE], tr["soh_pct"])
        p = m.predict(te[NUEVE])
        base = np.full(len(te), tr["soh_pct"].mean())
        fil.append(dict(fuente_fuera=fu, celdas=te["celda"].nunique(), ciclos=len(te),
                        rmse=round(rmse(te["soh_pct"], p), 2),
                        rmse_base=round(rmse(te["soh_pct"], base), 2),
                        nota="mejor que base" if rmse(te["soh_pct"], p) < rmse(te["soh_pct"], base)
                             else "NO le gana a la base"))
    r = pd.DataFrame(fil)
    print("   " + r.to_string(index=False).replace("\n", "\n   "))
    return r


if __name__ == "__main__":
    d = pd.read_csv(f"{SAL}/datasetglobal.csv")
    print(f"datasetglobal, {len(d)} ciclos, {d['celda'].nunique()} celdas, "
          f"{d['fuente'].nunique()} fuentes")
    resumen = {}
    for quim in ["NMC", "LFP"]:
        dq = d[d["quimica"] == quim].copy()
        resumen[quim] = evaluar(quim, dq)
        dejar_fuera(quim, dq)

    print(f"\n{'='*78}\nRESUMEN, RMSE en puntos de SoH, prueba por celda completa\n")
    print(pd.concat({k: v["rmse"] for k, v in resumen.items()}, axis=1).round(2).to_string())
