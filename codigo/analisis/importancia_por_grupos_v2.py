# -*- coding: utf-8 -*-
"""Importancia por grupos sobre el conjunto final, que es lo que responde la
critica de Hooker, Mentch & Zhou (2021) sobre variables correlacionadas.

Permuta en BLOQUE las variables que dicen lo mismo entre si, en vez de una por
una, porque el reparto dentro de un grupo colineal no es confiable pero el peso
del grupo completo si lo es.

Salida Entregables/08_Con_ISU/tablas/12_importancia_por_grupos.csv
"""
import warnings, os; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error
from xgboost import XGBRegressor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas")
SEM = 42
NMC_V = ["voltaje_medio_descarga_V", "pendiente_dvdt_media", "pendiente_dvdt_max", "c_rate_carga"]
LFP_V = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media", "pendiente_dvdt_max",
         "tiempo_fase_cv_s", "razon_cv", "q_cv_frac", "temperatura_C", "c_rate_carga"]
VARS = {"NMC": NMC_V, "LFP": LFP_V}
# los grupos salen de la correlacion medida, no de una idea previa
GRUPOS = {
 "NMC": {"pendientes dV/dt": ["pendiente_dvdt_media", "pendiente_dvdt_max"],
         "voltaje de descarga": ["voltaje_medio_descarga_V"],
         "condición de ensayo": ["c_rate_carga"]},
 "LFP": {"pendientes dV/dt": ["pendiente_dvdt_media", "pendiente_dvdt_max"],
         "fase de voltaje constante": ["tiempo_fase_cv_s", "razon_cv", "q_cv_frac"],
         "voltajes de descarga": ["voltaje_medio_descarga_V", "voltaje_min_V"],
         "condiciones de ensayo": ["temperatura_C", "c_rate_carga"]}}

def mk():
    return Pipeline([("i", SimpleImputer(strategy="median")),
                     ("m", XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06,
                                        subsample=0.9, colsample_bytree=0.9,
                                        random_state=SEM, n_jobs=-1, verbosity=0))])

d = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal_v2.csv"), low_memory=False)
d["tramo2"] = np.where(d.soh_pct > 70, "alto 85-70", "bajo 70-60")
rng = np.random.default_rng(SEM)
filas = []
print("IMPORTANCIA POR GRUPOS, conjunto final")
print("=" * 70)
for q in ["NMC", "LFP"]:
    vs, gr = VARS[q], GRUPOS[q]
    g = d[d.quimica == q].dropna(subset=vs + ["soh_pct"]).reset_index(drop=True)
    for pl, (itr, ite) in enumerate(GroupKFold(n_splits=5).split(g, groups=g.celda), 1):
        tr, te = g.iloc[itr], g.iloc[ite]
        m = mk(); m.fit(tr[vs], tr.soh_pct)
        for tnom in ["alto 85-70", "bajo 70-60", "toda la ventana"]:
            z = te if tnom == "toda la ventana" else te[te.tramo2 == tnom]
            if len(z) < 20 or z.celda.nunique() < 2: continue
            if len(z) > 1500: z = z.sample(1500, random_state=SEM)
            base = mean_squared_error(z.soh_pct, m.predict(z[vs])) ** 0.5
            for nom, cols in gr.items():
                for _ in range(6):
                    Xp = z[vs].copy()
                    idx = rng.permutation(len(Xp))
                    for c in cols:
                        Xp[c] = Xp[c].to_numpy()[idx]      # el bloque junto, preserva su relacion interna
                    filas.append(dict(quimica=q, tramo=tnom, grupo=nom, n_variables=len(cols),
                                      subida=mean_squared_error(z.soh_pct, m.predict(Xp)) ** 0.5 - base))
r = (pd.DataFrame(filas).groupby(["quimica", "tramo", "grupo", "n_variables"])["subida"]
       .agg(media="mean", ic_bajo=lambda x: np.percentile(x, 2.5),
            ic_alto=lambda x: np.percentile(x, 97.5)).reset_index().round(3))
r["ranking"] = r.groupby(["quimica", "tramo"])["media"].rank(ascending=False).astype(int)
r = r.sort_values(["quimica", "tramo", "ranking"])
r.to_csv(os.path.join(TAB, "12_importancia_por_grupos.csv"), index=False)
for q in ["NMC", "LFP"]:
    print(f"\n--- {q} ---")
    print(r[(r.quimica == q)][["tramo", "grupo", "n_variables", "media", "ic_bajo", "ic_alto", "ranking"]]
            .to_string(index=False))
print(f"\nescrito {os.path.join(TAB, '12_importancia_por_grupos.csv')}")
