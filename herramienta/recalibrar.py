# -*- coding: utf-8 -*-
"""
recalibrar.py  ·  Entrena un modelo propio con las celdas del laboratorio
Proyecto Capstone, Felipe Rojo Cortes, UCN

POR QUE HACE FALTA
    El modelo entregado no sirve con celdas de un proveedor que no estuvo en
    el entrenamiento. Esta medido, en seis de ocho casos estima peor que decir
    el promedio. La solucion no es cambiar de modelo, es recalibrarlo con
    celdas propias.

CUANTAS CELDAS
    Medido en seis laboratorios distintos.
        3 celdas   2,3 a 4,8 puntos de error, no alcanza
        8 celdas   2,0 a 3,8 puntos, empieza a servir
       12 celdas   1,6 a 3,2 puntos, ya sirve para decidir destino
       20 celdas   1,4 a 2,9 puntos, equivale al modelo del proyecto
       30 celdas   la mejora se aplana, no vale la pena seguir

QUE NECESITA
    Una carpeta con un CSV por celda. Cada CSV, un ciclo por fila, con las
    variables ya calculadas y la columna soh_pct medida en laboratorio.
    Se generan con el mismo pipeline de la ETL.

USO
    python3 herramienta/recalibrar.py --carpeta mis_celdas --quimica NMC
    python3 herramienta/recalibrar.py --carpeta mis_celdas --quimica NMC --salida mi_modelo.joblib
"""
import argparse, glob, os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARS = {"NMC": ["voltaje_medio_descarga_V", "pendiente_dvdt_media",
                "pendiente_dvdt_max", "c_rate_carga"],
        "LFP": ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
                "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac",
                "temperatura_C", "c_rate_carga"]}


def main():
    ap = argparse.ArgumentParser(description="Entrena un modelo con celdas propias")
    ap.add_argument("--carpeta", required=True)
    ap.add_argument("--quimica", required=True, choices=["NMC", "LFP"])
    ap.add_argument("--salida", default=None)
    a = ap.parse_args()

    from sklearn.model_selection import GroupKFold
    from sklearn.metrics import mean_squared_error
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    from xgboost import XGBRegressor
    import joblib

    vs = VARS[a.quimica]
    arch = sorted(glob.glob(os.path.join(a.carpeta, "*.csv")))
    if not arch:
        sys.exit(f"ERROR, no hay CSV en {a.carpeta}")
    partes = []
    for f in arch:
        d = pd.read_csv(f)
        if "celda" not in d.columns:
            d["celda"] = os.path.basename(f).replace(".csv", "")
        partes.append(d)
    d = pd.concat(partes, ignore_index=True)
    faltan = [c for c in vs + ["soh_pct"] if c not in d.columns]
    if faltan:
        sys.exit(f"ERROR, faltan columnas {faltan}")
    d = d.dropna(subset=["soh_pct"])
    d = d[(d.soh_pct <= 85) & (d.soh_pct >= 60)]
    n = d.celda.nunique()
    print(f"celdas {n}   ciclos en ventana {len(d)}")
    if n < 5:
        sys.exit("ERROR, hacen falta al menos 5 celdas. Con menos no se puede medir el error.")

    def mk():
        return Pipeline([("i", SimpleImputer(strategy="median")),
                         ("m", XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06,
                                            subsample=0.9, colsample_bytree=0.9,
                                            random_state=42, n_jobs=-1, verbosity=0))])

    pl = min(5, n)
    e, eb = [], []
    for rep in range(3):
        rs = np.random.RandomState(42 + rep)
        mapa = {c: i for i, c in enumerate(rs.permutation(d.celda.unique()))}
        for itr, ite in GroupKFold(n_splits=pl).split(d, groups=d.celda.map(mapa)):
            tr, te = d.iloc[itr], d.iloc[ite]
            m = mk(); m.fit(tr[vs], tr.soh_pct)
            e.append(mean_squared_error(te.soh_pct, m.predict(te[vs])) ** 0.5)
            eb.append(mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean())) ** 0.5)
    e, eb = np.array(e), np.array(eb)
    print(f"\nerror del modelo propio   {e.mean():.2f} puntos, mediana {np.median(e):.2f}, "
          f"rango {e.min():.2f} a {e.max():.2f}")
    print(f"error de decir el promedio {eb.mean():.2f} puntos")
    if e.mean() < eb.mean():
        print(f"el modelo le gana a la linea base por {eb.mean()/e.mean():.1f} veces")
    else:
        print("ATENCION, el modelo NO le gana a decir el promedio. Hacen falta mas celdas,")
        print("o las celdas que hay son demasiado parecidas entre si.")
    print(f"margen esperado, 9 de cada 10 casos   mas menos {np.percentile(e,90)*1.6:.1f} puntos")

    final = mk(); final.fit(d[vs], d.soh_pct)
    sal = a.salida or os.path.join(a.carpeta, f"modelo_propio_{a.quimica}.joblib")
    joblib.dump({"modelo": final, "variables": vs, "quimica": a.quimica,
                 "celdas": int(n), "ciclos": int(len(d)),
                 "error_validado": float(e.mean())}, sal)
    print(f"\nmodelo guardado en {sal}")
    if n < 12:
        print(f"AVISO, con {n} celdas el error todavia es alto. Con 12 a 20 mejora bastante.")


if __name__ == "__main__":
    main()
