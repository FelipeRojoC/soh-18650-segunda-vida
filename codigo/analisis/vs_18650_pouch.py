# -*- coding: utf-8 -*-
"""18650 contra pouch, cuatro preguntas distintas y las cuatro medidas.
Salida Entregables/08_Con_ISU/tablas/13_vs_18650_pouch.csv
"""
import warnings, os; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, mean_absolute_error
from xgboost import XGBRegressor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas")
SEM = 42
NMC_V = ["voltaje_medio_descarga_V", "pendiente_dvdt_media", "pendiente_dvdt_max", "c_rate_carga"]

def mk():
    return Pipeline([("i", SimpleImputer(strategy="median")),
                     ("m", XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06,
                                        subsample=0.9, colsample_bytree=0.9,
                                        random_state=SEM, n_jobs=-1, verbosity=0))])

log = []
def P(x=""): log.append(x); print(x, flush=True)

d = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal_v2.csv"), low_memory=False)
g = d[d.quimica == "NMC"].dropna(subset=NMC_V + ["soh_pct"]).reset_index(drop=True)
g["es_pouch"] = g.formato.astype(str).str.contains("pouch", case=False)
P("18650 CONTRA POUCH, en NMC que es donde conviven los dos formatos")
P("=" * 74)
P(f"18650  {int((~g.es_pouch).sum())} ciclos, {g[~g.es_pouch].celda.nunique()} celdas, "
  f"{g[~g.es_pouch].fuente.nunique()} fuentes")
P(f"pouch  {int(g.es_pouch.sum())} ciclos, {g[g.es_pouch].celda.nunique()} celdas, "
  f"{g[g.es_pouch].fuente.nunique()} fuentes")

filas = []
# ---------------------------------------------------- 1. error por formato, celda nueva
P("\n[1] error en una celda nueva del mismo formato y fuente")
pred = []
for rep in range(3):
    rs = np.random.RandomState(SEM + rep)
    mapa = {c: i for i, c in enumerate(rs.permutation(g.celda.unique()))}
    for itr, ite in GroupKFold(n_splits=5).split(g, groups=g.celda.map(mapa)):
        tr, te = g.iloc[itr], g.iloc[ite]
        m = mk(); m.fit(tr[NMC_V], tr.soh_pct)
        t = te.copy(); t["pred"] = m.predict(te[NMC_V]); pred.append(t)
pr = pd.concat(pred)
for nom, z in (("18650", pr[~pr.es_pouch]), ("pouch", pr[pr.es_pouch])):
    e = mean_squared_error(z.soh_pct, z.pred) ** 0.5
    filas.append(dict(pregunta="1. celda nueva del mismo formato", caso=nom, celdas=z.celda.nunique(),
                      ciclos=len(z), valor=e,
                      p90=float(np.percentile(abs(z.soh_pct - z.pred), 90))))
    P(f"   {nom:8} {e:6.2f} puntos   p90 {np.percentile(abs(z.soh_pct-z.pred),90):5.2f}   "
      f"{z.celda.nunique()} celdas")

# ---------------------------------------------------- 2. transferencia, dejar el formato fuera
P("\n[2] dejar el formato completo fuera del entrenamiento")
for nom, mask in (("pouch fuera", g.es_pouch), ("18650 fuera", ~g.es_pouch)):
    tr, te = g[~mask], g[mask]
    m = mk(); m.fit(tr[NMC_V], tr.soh_pct)
    e = mean_squared_error(te.soh_pct, m.predict(te[NMC_V])) ** 0.5
    b = mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean())) ** 0.5
    filas.append(dict(pregunta="2. dejar el formato fuera", caso=nom, celdas=te.celda.nunique(),
                      ciclos=len(te), valor=e, p90=b))
    P(f"   {nom:12} modelo {e:6.2f}   linea base {b:6.2f}   "
      f"{'le gana' if e < b else 'NO le gana'}")

# ---------------------------------------------------- 3. el pouch dentro, estorba a las 18650?
P("\n[3] con el pouch dentro del entrenamiento, que pasa con las 18650")
P("    se evalua siempre sobre las MISMAS celdas 18650, lo unico que cambia es el entrenamiento")
for etq, base_df in (("con pouch", g), ("sin pouch", g[~g.es_pouch])):
    bd = base_df.reset_index(drop=True)
    acc = []
    for rep in range(3):
        rs = np.random.RandomState(SEM + rep)
        mapa = {c: i for i, c in enumerate(rs.permutation(bd.celda.unique()))}
        for itr, ite in GroupKFold(n_splits=5).split(bd, groups=bd.celda.map(mapa)):
            tr, te = bd.iloc[itr], bd.iloc[ite]
            m = mk(); m.fit(tr[NMC_V], tr.soh_pct)
            t = te.copy(); t["pred"] = m.predict(te[NMC_V]); acc.append(t)
    z = pd.concat(acc)
    z = z[~z.es_pouch]
    e = mean_squared_error(z.soh_pct, z.pred) ** 0.5
    filas.append(dict(pregunta="3. efecto del pouch sobre las 18650", caso=etq,
                      celdas=z.celda.nunique(), ciclos=len(z), valor=e, p90=np.nan))
    P(f"   entrenando {etq:10} error sobre las 18650  {e:6.2f} puntos  ({len(z)} ciclos)")

# ---------------------------------------------------- 4. escala de las variables
P("\n[4] escala de cada variable, mediana por formato")
for v in NMC_V:
    a = g.loc[~g.es_pouch, v].median(); b = g.loc[g.es_pouch, v].median()
    raz = b / a if a else np.nan
    filas.append(dict(pregunta="4. escala de la variable", caso=v, celdas=np.nan, ciclos=np.nan,
                      valor=float(a), p90=float(b)))
    P(f"   {v:28} 18650 {a:11.5g}   pouch {b:11.5g}   razon {raz:6.2f}")

pd.DataFrame(filas).round(4).to_csv(os.path.join(TAB, "13_vs_18650_pouch.csv"), index=False)
open(os.path.join(RAIZ, "Entregables", "08_Con_ISU", "RESUMEN_FORMATOS.txt"), "w",
     encoding="utf-8").write("\n".join(log))
print(f"\nescrito {os.path.join(TAB, '13_vs_18650_pouch.csv')}")
