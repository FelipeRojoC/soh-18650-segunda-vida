# -*- coding: utf-8 -*-
"""Caso de negocio sobre el conjunto integrado con ISU, y modelos finales guardados.

Tres formas de decidir sobre LAS MISMAS celdas de prueba
  1. A ciegas              predecir el promedio del lote
  2. Por el historial      lo unico que trae la ficha del equipo retirado
  3. Con la herramienta    las variables medidas en un ciclo

Se mide el porcentaje de celdas mal clasificadas PARA CADA UMBRAL entre 62,5 y 83,
promediando, para no fijar el umbral de antemano, y separando los dos tipos de error.
Todo con validacion cruzada por celda, cinco pliegues por tres repeticiones.

Aviso declarado. En ISU-ILCC y UConn-ILCC la columna de ciclo es el indice del punto
de chequeo y no un conteo de ciclos. Es monotona con el uso, asi que sirve como
historial, pero no es la misma magnitud que en las otras fuentes.

Salida  Entregables/08_Con_ISU/tablas/07_valor_negocio.csv y modelos finales
"""
import warnings, os, time; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, joblib
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error
from xgboost import XGBRegressor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENT = os.path.join(RAIZ, "Entregables", "08_Con_ISU")
TAB = os.path.join(ENT, "tablas"); MOD = os.path.join(ENT, "modelos")
os.makedirs(MOD, exist_ok=True)
SEM = 42
UMBRALES = np.arange(62.5, 83.5, 0.5)

NMC_V = ["voltaje_medio_descarga_V", "pendiente_dvdt_media", "pendiente_dvdt_max", "c_rate_carga"]
LFP_V = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media", "pendiente_dvdt_max",
         "tiempo_fase_cv_s", "razon_cv", "q_cv_frac", "temperatura_C", "c_rate_carga"]
VARS = {"NMC": NMC_V, "LFP": LFP_V}
HIST = {"NMC": ["ciclo"], "LFP": ["ciclo", "temperatura_C"]}

log = []
def P(s=""): log.append(s); print(s, flush=True)

def nuevo_modelo():
    return Pipeline([("imp", SimpleImputer(strategy="median")),
                     ("m", XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06,
                                        subsample=0.9, colsample_bytree=0.9,
                                        random_state=SEM, n_jobs=-1, verbosity=0))])

t0 = time.time()
d = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal_v2.csv"), low_memory=False)
P("CASO DE NEGOCIO SOBRE EL CONJUNTO INTEGRADO")
P("=" * 74)
filas, det = [], []
for q in ["NMC", "LFP"]:
    vs, hs = VARS[q], HIST[q]
    g = d[d.quimica == q].dropna(subset=vs + ["soh_pct"]).reset_index(drop=True)
    P(f"\n{q}   {len(g)} ciclos   {g.celda.nunique()} celdas   {g.fuente.nunique()} fuentes")
    pred = []
    for rep in range(3):
        rs = np.random.RandomState(SEM + rep)
        mapa = {c: i for i, c in enumerate(rs.permutation(g.celda.unique()))}
        for itr, ite in GroupKFold(n_splits=5).split(g, groups=g.celda.map(mapa)):
            tr, te = g.iloc[itr], g.iloc[ite]
            t = te[["celda", "fuente", "soh_pct"]].copy()
            t["A ciegas"] = tr.soh_pct.mean()
            mh = nuevo_modelo(); mh.fit(tr[hs], tr.soh_pct); t["Por el historial"] = mh.predict(te[hs])
            mt = nuevo_modelo(); mt.fit(tr[vs], tr.soh_pct); t["Con la herramienta"] = mt.predict(te[vs])
            pred.append(t)
    pr = pd.concat(pred, ignore_index=True)
    for met in ["A ciegas", "Por el historial", "Con la herramienta"]:
        mal, acep, rech = [], [], []
        for u in UMBRALES:
            real = pr.soh_pct >= u
            est = pr[met] >= u
            mal.append(100 * float((real != est).mean()))
            acep.append(100 * float((~real & est).mean()))
            rech.append(100 * float((real & ~est).mean()))
        filas.append(dict(quimica=q, metodo=met,
                          rmse=mean_squared_error(pr.soh_pct, pr[met]) ** 0.5,
                          mal_clasificadas_pct=float(np.mean(mal)),
                          acepta_de_mas_pct=float(np.mean(acep)),
                          rechaza_de_mas_pct=float(np.mean(rech)),
                          peor_umbral_pct=float(np.max(mal))))
        for u, m, a, r in zip(UMBRALES, mal, acep, rech):
            det.append(dict(quimica=q, metodo=met, umbral=u, mal_pct=m,
                            acepta_de_mas=a, rechaza_de_mas=r))
    # modelo final entregado, entrenado con todo
    mf = nuevo_modelo(); mf.fit(g[vs], g.soh_pct)
    joblib.dump({"modelo": mf, "variables": vs, "quimica": q,
                 "conjunto": "datasetglobal_v2", "fecha": "2026-11-27"},
                os.path.join(MOD, f"modelo_final_{q}.joblib"))
    P(f"   modelo final guardado con {len(vs)} variables")

r = pd.DataFrame(filas).round(2)
r.to_csv(os.path.join(TAB, "07_valor_negocio.csv"), index=False)
pd.DataFrame(det).round(3).to_csv(os.path.join(TAB, "07b_valor_negocio_por_umbral.csv"), index=False)
P("\n" + "=" * 74)
P("Celdas mal clasificadas, promediando todos los umbrales entre 62,5 y 83")
P(r.to_string(index=False))
P("")
for q in ["NMC", "LFP"]:
    z = r[r.quimica == q].set_index("metodo")
    P(f"{q}   a ciegas {z.loc['A ciegas','mal_clasificadas_pct']:.1f}%"
      f"   historial {z.loc['Por el historial','mal_clasificadas_pct']:.1f}%"
      f"   herramienta {z.loc['Con la herramienta','mal_clasificadas_pct']:.1f}%"
      f"   mejora frente al historial {z.loc['Por el historial','mal_clasificadas_pct']/max(1e-9,z.loc['Con la herramienta','mal_clasificadas_pct']):.1f} veces")
P(f"\nterminado en {time.time()-t0:.0f} s")
open(os.path.join(ENT, "RESUMEN_NEGOCIO.txt"), "w", encoding="utf-8").write("\n".join(log))
