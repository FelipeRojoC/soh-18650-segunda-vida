# -*- coding: utf-8 -*-
"""Integra ISU-ILCC al conjunto y vuelve a medir todo lo que depende de el.
Salida Entregables/08_Con_ISU/
"""
import warnings, os, glob, time, itertools; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from xgboost import XGBRegressor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENT = os.path.join(RAIZ, "Entregables", "08_Con_ISU")
TAB = os.path.join(ENT, "tablas"); os.makedirs(TAB, exist_ok=True)
SEM = 42

# NMC pierde voltaje minimo y temperatura al entrar ISU, y esta justificado abajo
NMC_V = ["voltaje_medio_descarga_V", "pendiente_dvdt_media", "pendiente_dvdt_max", "c_rate_carga"]
LFP_V = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media", "pendiente_dvdt_max",
         "tiempo_fase_cv_s", "razon_cv", "q_cv_frac", "temperatura_C", "c_rate_carga"]
VARS = {"NMC": NMC_V, "LFP": LFP_V}
BONITO = {"voltaje_medio_descarga_V": "voltaje medio de descarga", "voltaje_min_V": "voltaje mínimo",
          "pendiente_dvdt_media": "pendiente dV/dt media", "pendiente_dvdt_max": "pendiente dV/dt máxima",
          "temperatura_C": "temperatura", "c_rate_carga": "tasa de carga",
          "tiempo_fase_cv_s": "duración de la fase CV", "razon_cv": "razón CV",
          "q_cv_frac": "carga en fase CV"}
log = []
def P(s=""): log.append(s); print(s, flush=True)

t0 = time.time()
base = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal.csv"), low_memory=False)
isu = pd.concat([pd.read_csv(f) for f in
                 sorted(glob.glob(os.path.join(RAIZ, "proyecto", "salida_pouch",
                                               "ciclos_isu", "ISU-ILCC__*.csv")))],
                ignore_index=True)
isu = isu[(isu.soh_pct <= 85) & (isu.soh_pct >= 60)].copy()
isu["nominal_Ah"] = 0.25
isu["tramo"] = pd.cut(isu.soh_pct, [60, 65, 70, 75, 80, 85],
                      labels=["60-65", "65-70", "70-75", "75-80", "80-85"], include_lowest=True).astype(str)
comunes = [c for c in base.columns if c in isu.columns]
d = pd.concat([base, isu[comunes]], ignore_index=True)
d = d.dropna(subset=["soh_pct"])
d["tramo2"] = np.where(d.soh_pct > 70, "alto 85-70", "bajo 70-60")

P("INTEGRACION DE ISU-ILCC")
P("=" * 78)
P(f"conjunto base   {len(base)} filas")
P(f"ISU en ventana  {len(isu)} filas, {isu.celda.nunique()} celdas")
P(f"conjunto nuevo  {len(d)} filas, {d.celda.nunique()} celdas, {d.fuente.nunique()} fuentes")

P("""
POR QUE NMC PIERDE DOS VARIABLES AL ENTRAR ISU
  voltaje minimo   ISU corta la descarga en 3,000 V y las otras cuatro fuentes en 2,500 V.
                   La variable seria un identificador perfecto de la fuente, no una senal.
  temperatura      ISU no la entrega. El archivo de condiciones esta en otro recurso del
                   repositorio que no se pudo descargar.
  Medido antes de integrar, sacar la temperatura del NMC cuesta 0,09 puntos de RMSE, de
  1,892 a 1,986, dentro de una desviacion de 0,67.""")

# ------------------------------------------------------------ cobertura
f1 = []
for q in ["NMC", "LFP"]:
    z = d[d.quimica == q].dropna(subset=VARS[q])
    for fu, g in z.groupby("fuente"):
        gb = g[g.soh_pct <= 70]
        f1.append(dict(quimica=q, fuente=fu, celdas=g.celda.nunique(), ciclos=len(g),
                       celdas_bajo70=gb.celda.nunique(), ciclos_bajo70=len(gb),
                       soh_min=g.soh_pct.min()))
r1 = pd.DataFrame(f1).round(2); r1.to_csv(os.path.join(TAB, "01_cobertura_con_isu.csv"), index=False)
P("\n[1] cobertura por fuente con ISU dentro\n" + r1.to_string(index=False))
for q in ["NMC", "LFP"]:
    z = d[d.quimica == q].dropna(subset=VARS[q]); zb = z[z.soh_pct <= 70]
    P(f"   {q} bajo 70%   {len(zb)} ciclos, {zb.celda.nunique()} celdas, {zb.fuente.nunique()} fuentes")

# ------------------------------------------------------------ desempeno
def modelos():
    return {"Regresion lineal": LinearRegression(),
            "Random Forest": RandomForestRegressor(n_estimators=300, random_state=SEM, n_jobs=-1),
            "XGBoost": XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06, subsample=0.9,
                                    colsample_bytree=0.9, random_state=SEM, n_jobs=-1, verbosity=0)}

P("\n[2] validacion cruzada repetida, 5 pliegues por 3 repeticiones")
f2 = []
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    for etiqueta, z in (("con ISU", d), ("sin ISU", d[d.fuente != "ISU-ILCC"])):
        g = z[z.quimica == q].dropna(subset=vs).reset_index(drop=True)
        if g.celda.nunique() < 10: continue
        for rep in range(3):
            rs = np.random.RandomState(SEM + rep)
            mapa = {c: i for i, c in enumerate(rs.permutation(g.celda.unique()))}
            for itr, ite in GroupKFold(n_splits=5).split(g, groups=g.celda.map(mapa)):
                tr, te = g.iloc[itr], g.iloc[ite]
                f2.append(dict(conjunto=etiqueta, quimica=q, modelo="Linea base",
                               rmse=mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean()))**0.5))
                for nom, m in modelos().items():
                    m.fit(tr[vs], tr.soh_pct)
                    f2.append(dict(conjunto=etiqueta, quimica=q, modelo=nom,
                                   rmse=mean_squared_error(te.soh_pct, m.predict(te[vs]))**0.5))
r2 = (pd.DataFrame(f2).groupby(["conjunto", "quimica", "modelo"])["rmse"]
        .agg(media="mean", mediana="median", desv="std", minimo="min", maximo="max")
        .reset_index().round(3))
r2.to_csv(os.path.join(TAB, "02_validacion_cruzada.csv"), index=False)
P(r2.to_string(index=False))

# ------------------------------------------------------------ dejar fuente fuera
P("\n[3] dejar una fuente fuera, con ISU dentro del entrenamiento")
f3 = []
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    g = d[d.quimica == q].dropna(subset=vs)
    for fu in sorted(g.fuente.unique()):
        tr, te = g[g.fuente != fu], g[g.fuente == fu]
        if tr.celda.nunique() < 10 or len(te) < 50: continue
        m = XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06, subsample=0.9,
                         colsample_bytree=0.9, random_state=SEM, n_jobs=-1, verbosity=0)
        m.fit(tr[vs], tr.soh_pct)
        rmse = mean_squared_error(te.soh_pct, m.predict(te[vs]))**0.5
        rb = mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean()))**0.5
        f3.append(dict(quimica=q, fuente_fuera=fu, formato=str(te.formato.iloc[0]),
                       celdas=te.celda.nunique(), ciclos=len(te), rmse=rmse, rmse_base=rb,
                       le_gana=bool(rmse < rb)))
r3 = pd.DataFrame(f3).round(3); r3.to_csv(os.path.join(TAB, "03_dejar_fuente_fuera.csv"), index=False)
P(r3.to_string(index=False))
P(f"   le gana a la base en {int(r3.le_gana.sum())} de {len(r3)} casos")

# ------------------------------------------------------------ importancia
def perm(m, X, y, cols, rep=6, rng=None):
    rng = rng or np.random.default_rng(SEM)
    b = mean_squared_error(y, m.predict(X))**0.5
    out = {}
    for c in cols:
        v = []
        for _ in range(rep):
            Xp = X.copy(); Xp[c] = Xp[c].to_numpy()[rng.permutation(len(Xp))]
            v.append(mean_squared_error(y, m.predict(Xp))**0.5 - b)
        out[c] = v
    return out

P("\n[4] importancia por permutacion con ISU dentro")
f4 = []
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    g = d[d.quimica == q].dropna(subset=vs).reset_index(drop=True)
    for pl, (itr, ite) in enumerate(GroupKFold(n_splits=5).split(g, groups=g.celda), 1):
        tr, te = g.iloc[itr], g.iloc[ite]
        m = XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06, subsample=0.9,
                         colsample_bytree=0.9, random_state=SEM, n_jobs=-1, verbosity=0)
        m.fit(tr[vs], tr.soh_pct)
        for tnom in ["alto 85-70", "bajo 70-60"]:
            s = te[te.tramo2 == tnom]
            if len(s) < 20 or s.celda.nunique() < 2: continue
            if len(s) > 1500: s = s.sample(1500, random_state=SEM)
            for c, vals in perm(m, s[vs], s.soh_pct, vs).items():
                for v in vals:
                    f4.append(dict(quimica=q, tramo=tnom, variable=BONITO[c],
                                   n_filas=len(s), subida=v, pliegue=pl))
r4 = (pd.DataFrame(f4).groupby(["quimica", "tramo", "variable"])["subida"]
        .agg(media="mean", ic_bajo=lambda x: np.percentile(x, 2.5),
             ic_alto=lambda x: np.percentile(x, 97.5)).reset_index().round(4))
r4["ranking"] = r4.groupby(["quimica", "tramo"])["media"].rank(ascending=False).astype(int)
r4 = r4.sort_values(["quimica", "tramo", "ranking"])
r4.to_csv(os.path.join(TAB, "04_importancia.csv"), index=False)
P(r4.to_string(index=False))

from scipy.stats import spearmanr
P("\n[5] estabilidad del orden entre el tramo alto y el bajo")
f5 = []
for q in ["NMC", "LFP"]:
    piv = r4[r4.quimica == q].pivot_table(index="variable", columns="tramo", values="media").dropna()
    if piv.shape[1] == 2 and len(piv) >= 3:
        rho = spearmanr(piv.iloc[:, 0], piv.iloc[:, 1]).statistic
        f5.append(dict(quimica=q, variables=len(piv), correlacion_de_orden=round(float(rho), 2)))
        P(f"   {q}   correlacion de orden {rho:+.2f}   sobre {len(piv)} variables")
pd.DataFrame(f5).to_csv(os.path.join(TAB, "05_estabilidad_orden.csv"), index=False)

d.to_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal_v2.csv"), index=False)
P(f"\nconjunto integrado escrito en salida_notebook/datasetglobal_v2.csv")
P(f"terminado en {time.time()-t0:.0f} s")
open(os.path.join(ENT, "RESUMEN.txt"), "w", encoding="utf-8").write("\n".join(log))
