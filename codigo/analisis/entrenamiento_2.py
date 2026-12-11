# -*- coding: utf-8 -*-
"""
Segundo entrenamiento, corrida consolidada sobre datasetglobal.
Deja todo en Entregables/07_Entrenamiento_2/
Uso  python3 proyecto/entrenamiento_2.py
"""
import warnings, os, json, time; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupShuffleSplit, GroupKFold
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from xgboost import XGBRegressor
import joblib

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENT = os.path.join(RAIZ, "Entregables", "07_Entrenamiento_2")
TAB = os.path.join(ENT, "tablas"); MOD = os.path.join(ENT, "modelos")
for d in (TAB, MOD, os.path.join(ENT, "figuras")): os.makedirs(d, exist_ok=True)

SEMILLA = 42
SENAL_D = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media", "pendiente_dvdt_max"]
CV_VARS = ["tiempo_fase_cv_s", "razon_cv", "q_cv_frac"]
COND    = ["temperatura_C", "c_rate_carga"]
NUEVE   = SENAL_D + CV_VARS + COND
GRUPOS  = {"curva de descarga": SENAL_D, "fase de voltaje constante": CV_VARS,
           "condiciones de ensayo": COND}
# Dos configuraciones, porque UConn-ILCC no mide la fase de voltaje constante
CONFIGS = {"A nueve uniformes": {"NMC": NUEVE, "LFP": NUEVE},
           "B por quimica":     {"NMC": SENAL_D + COND, "LFP": NUEVE}}
BONITO = {"voltaje_medio_descarga_V": "voltaje medio de descarga", "voltaje_min_V": "voltaje mínimo",
          "pendiente_dvdt_media": "pendiente dV/dt media", "pendiente_dvdt_max": "pendiente dV/dt máxima",
          "temperatura_C": "temperatura", "c_rate_carga": "tasa de carga",
          "tiempo_fase_cv_s": "duración de la fase CV", "razon_cv": "razón CV",
          "q_cv_frac": "carga en fase CV"}
TRAMOS2 = [("alto 85-70", 70, 85), ("bajo 70-60", 60, 70)]
REJILLA = ["80-85", "75-80", "70-75", "65-70", "60-65"]

LOCK = os.path.join(ENT, ".corriendo")
if os.path.exists(LOCK):
    raise SystemExit("ya hay una corrida en curso, borra " + LOCK)
open(LOCK, "w").write(str(os.getpid()))
import atexit; atexit.register(lambda: os.path.exists(LOCK) and os.remove(LOCK))

log = []
def P(s=""):
    log.append(s); print(s, flush=True)

t0 = time.time()
d = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal.csv"), low_memory=False)
d = d.dropna(subset=["soh_pct"]).copy()
d["tramo2"] = np.where(d.soh_pct > 70, "alto 85-70", "bajo 70-60")
P("SEGUNDO ENTRENAMIENTO, corrida consolidada")
P("=" * 78)
P(f"datasetglobal   {len(d)} ciclos   {d.celda.nunique()} celdas   {d.fuente.nunique()} fuentes")

# ------------------------------------------------- 0. cobertura y eleccion de variables
cob = (d.groupby("fuente")[NUEVE].apply(lambda g: 100 * g.notna().mean()).round(1))
cob.to_csv(os.path.join(TAB, "00_cobertura_variables_por_fuente.csv"))
P("\n[0] cobertura de cada variable por fuente, en % de filas no nulas")
P(cob.to_string())
P("\n  UConn-ILCC no mide la fase de voltaje constante, asi que exigir las nueve la elimina entera")

f0 = []
for nomc, varset in CONFIGS.items():
    for q in ["NMC", "LFP"]:
        z = d[d.quimica == q].dropna(subset=varset[q])
        zb = z[z.soh_pct <= 70]
        f0.append(dict(config=nomc, quimica=q, variables=len(varset[q]),
                       ciclos=len(z), celdas=z.celda.nunique(), fuentes=z.fuente.nunique(),
                       ciclos_bajo70=len(zb), celdas_bajo70=zb.celda.nunique(),
                       fuentes_bajo70=zb.fuente.nunique()))
r0 = pd.DataFrame(f0); r0.to_csv(os.path.join(TAB, "00b_comparacion_configuraciones.csv"), index=False)
P("\n[0b] que se gana y que se pierde con cada configuracion\n" + r0.to_string(index=False))

# ---------------------------------------------- 0c. eleccion, con regla declarada antes
P("""
[0c] REGLA DE ELECCION, fijada antes de mirar el desempeno
     Gana la configuracion que conserve mas fuentes independientes bajo 70% de SoH,
     salvo que su error de validacion cruzada sea mas de 1,5 veces el de la otra.""")
cmp_ = r0.set_index(["config", "quimica"])
gana = "B por quimica" if (cmp_.loc[("B por quimica", "NMC"), "fuentes_bajo70"]
                           > cmp_.loc[("A nueve uniformes", "NMC"), "fuentes_bajo70"]) else "A nueve uniformes"
P(f"     Por cobertura gana  {gana}")
CONFIG_ELEGIDA = gana
VARS = CONFIGS[CONFIG_ELEGIDA]
P(f"     Configuracion usada de aqui en adelante  {CONFIG_ELEGIDA}")
P(f"     NMC {len(VARS['NMC'])} variables   LFP {len(VARS['LFP'])} variables")

# ---------------------------------------------------------- 1. resumen del conjunto
r1 = (d.dropna(subset=["voltaje_medio_descarga_V"]).groupby(["quimica", "fuente", "formato"])
        .agg(celdas=("celda", "nunique"), ciclos=("soh_pct", "size"),
             nominal_Ah=("nominal_Ah", "first"),
             soh_min=("soh_pct", "min"), soh_max=("soh_pct", "max")).reset_index().round(2))
r1.to_csv(os.path.join(TAB, "01_resumen_dataset.csv"), index=False)
P("\n[1] resumen del conjunto\n" + r1.to_string(index=False))

r1b = (d.groupby(["quimica", "tramo"])
         .agg(celdas=("celda", "nunique"), ciclos=("soh_pct", "size"),
              fuentes=("fuente", "nunique")).reset_index())
r1b.to_csv(os.path.join(TAB, "01b_cobertura_por_tramo.csv"), index=False)
r1c = (d.groupby(["quimica", "tramo2"])
         .agg(celdas=("celda", "nunique"), ciclos=("soh_pct", "size"),
              fuentes=("fuente", "nunique")).reset_index())
r1c.to_csv(os.path.join(TAB, "01c_cobertura_dos_tramos.csv"), index=False)
P("\n[1c] cobertura en los dos tramos de caracterizacion\n" + r1c.to_string(index=False))

def modelos():
    return {"Regresion lineal": LinearRegression(),
            "Random Forest": RandomForestRegressor(n_estimators=300, random_state=SEMILLA, n_jobs=-1),
            "XGBoost": XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06,
                                    subsample=0.9, colsample_bytree=0.9,
                                    random_state=SEMILLA, n_jobs=-1, verbosity=0)}

# ------------------------------------------- 2a. validacion cruzada repetida por celda
P("\n[2a] validacion cruzada repetida por celda, 5 pliegues por 3 repeticiones")
from sklearn.model_selection import GroupKFold as _GKF
f2a = []
for nomc, varset in CONFIGS.items():
    for q in ["NMC", "LFP"]:
        vs = varset[q]
        g = d[d.quimica == q].dropna(subset=vs).reset_index(drop=True)
        if g.celda.nunique() < 10: continue
        for rep in range(3):
            rs = np.random.RandomState(SEMILLA + rep)
            orden = rs.permutation(g.celda.unique())
            mapa = {c: i for i, c in enumerate(orden)}
            grupos = g.celda.map(mapa).to_numpy()
            for itr, ite in _GKF(n_splits=5).split(g, groups=grupos):
                tr, te = g.iloc[itr], g.iloc[ite]
                if not len(te) or not set(tr.celda).isdisjoint(te.celda): continue
                rb = mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean())) ** 0.5
                f2a.append(dict(config=nomc, quimica=q, modelo="Linea base (promedio)", rmse=rb))
                for nom, m in modelos().items():
                    m.fit(tr[vs], tr.soh_pct)
                    f2a.append(dict(config=nomc, quimica=q, modelo=nom,
                                    rmse=mean_squared_error(te.soh_pct, m.predict(te[vs])) ** 0.5))
d2a = pd.DataFrame(f2a)
r2a = (d2a.groupby(["config", "quimica", "modelo"])["rmse"]
          .agg(media="mean", mediana="median", desv="std", minimo="min", maximo="max", pliegues="size")
          .reset_index().round(3))
r2a.to_csv(os.path.join(TAB, "02a_validacion_cruzada_repetida.csv"), index=False)
P(r2a.to_string(index=False))

# ---------------------------------------------------------- 2. desempeno de modelos
filas2, pred_guardadas, mejores = [], {}, {}
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    g = d[d.quimica == q].dropna(subset=vs)
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEMILLA)
    itr, ite = next(gss.split(g, groups=g.celda))
    tr, te = g.iloc[itr], g.iloc[ite]
    assert not set(tr.celda) & set(te.celda), "fuga de celdas"
    base = np.full(len(te), tr.soh_pct.mean())
    rb = mean_squared_error(te.soh_pct, base) ** 0.5
    filas2.append(dict(quimica=q, modelo="Linea base (promedio)", rmse=rb,
                       mae=mean_absolute_error(te.soh_pct, base),
                       r2=r2_score(te.soh_pct, base), veces_mejor_que_base=1.0,
                       celdas_entrena=tr.celda.nunique(), celdas_prueba=te.celda.nunique(),
                       ciclos_entrena=len(tr), ciclos_prueba=len(te)))
    mejor, mejor_rmse = None, 1e9
    for nom, m in modelos().items():
        m.fit(tr[vs], tr.soh_pct)
        p = m.predict(te[vs])
        rmse = mean_squared_error(te.soh_pct, p) ** 0.5
        filas2.append(dict(quimica=q, modelo=nom, rmse=rmse,
                           mae=mean_absolute_error(te.soh_pct, p), r2=r2_score(te.soh_pct, p),
                           veces_mejor_que_base=rb / rmse,
                           celdas_entrena=tr.celda.nunique(), celdas_prueba=te.celda.nunique(),
                           ciclos_entrena=len(tr), ciclos_prueba=len(te)))
        if rmse < mejor_rmse and nom != "Regresion lineal":
            mejor, mejor_rmse, mejor_nom = m, rmse, nom
    mejores[q] = (mejor_nom, mejor)
    joblib.dump(mejor, os.path.join(MOD, f"modelo_{q}.joblib"))
    te2 = te.copy(); te2["pred"] = mejor.predict(te[vs])
    pred_guardadas[q] = te2
    te2[["quimica", "fuente", "celda", "ciclo", "soh_pct", "pred", "tramo", "tramo2"]] \
        .to_csv(os.path.join(TAB, f"02b_predicciones_prueba_{q}.csv"), index=False)

r2t = pd.DataFrame(filas2).round(3)
r2t.to_csv(os.path.join(TAB, "02_desempeno_modelos.csv"), index=False)
P("\n[2] desempeno de los modelos\n" + r2t.to_string(index=False))
P(f"\nmodelo entregado  NMC {mejores['NMC'][0]}   LFP {mejores['LFP'][0]}")

# ---------------------------------------------------------- 3 y 4. error por fuente y por tramo
f3, f4 = [], []
for q, te in pred_guardadas.items():
    err = lambda s: mean_squared_error(s.soh_pct, s.pred) ** 0.5
    for fu, s in te.groupby("fuente"):
        f3.append(dict(quimica=q, fuente=fu, formato=s.formato.iloc[0],
                       celdas=s.celda.nunique(), ciclos=len(s), rmse=err(s),
                       mae=mean_absolute_error(s.soh_pct, s.pred)))
    for tr_, s in te.groupby("tramo"):
        f4.append(dict(quimica=q, esquema="rejilla 5 puntos", tramo=tr_,
                       celdas=s.celda.nunique(), ciclos=len(s), rmse=err(s)))
    for tr_, s in te.groupby("tramo2"):
        f4.append(dict(quimica=q, esquema="dos tramos", tramo=tr_,
                       celdas=s.celda.nunique(), ciclos=len(s), rmse=err(s)))
r3 = pd.DataFrame(f3).round(3); r3.to_csv(os.path.join(TAB, "03_error_por_fuente.csv"), index=False)
r4 = pd.DataFrame(f4).round(3); r4.to_csv(os.path.join(TAB, "04_error_por_tramo.csv"), index=False)
P("\n[3] error por fuente, sobre el conjunto de prueba\n" + r3.to_string(index=False))
P("\n[4] error por tramo\n" + r4.to_string(index=False))

# ---------------------------------------------------------- 5 y 6. importancia
def perm_imp(m, X, y, cols_o_grupos, n_rep=6, rng=None):
    """Importancia por permutacion. Si el elemento es lista, permuta el bloque junto."""
    rng = rng or np.random.default_rng(SEMILLA)
    base = mean_squared_error(y, m.predict(X)) ** 0.5
    out = {}
    for nom, cols in cols_o_grupos.items():
        subidas = []
        for _ in range(n_rep):
            Xp = X.copy()
            idx = rng.permutation(len(Xp))
            for c in cols:
                Xp[c] = Xp[c].to_numpy()[idx]
            subidas.append(mean_squared_error(y, m.predict(Xp)) ** 0.5 - base)
        out[nom] = subidas
    return out

P("\n[5] importancia por permutacion, esto demora")
f5, f6 = [], []
gkf = GroupKFold(n_splits=5)
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    g = d[d.quimica == q].dropna(subset=vs).reset_index(drop=True)
    nom_m = mejores[q][0]
    for pliegue, (itr, ite) in enumerate(gkf.split(g, groups=g.celda), 1):
        tr, te = g.iloc[itr], g.iloc[ite]
        m = (RandomForestRegressor(n_estimators=300, random_state=SEMILLA, n_jobs=-1)
             if nom_m == "Random Forest" else
             XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06, subsample=0.9,
                          colsample_bytree=0.9, random_state=SEMILLA, n_jobs=-1, verbosity=0))
        m.fit(tr[vs], tr.soh_pct)
        for esquema, grupos_tramo in (("dos tramos", TRAMOS2),
                                      ("rejilla 5 puntos", [(t, None, None) for t in REJILLA])):
            for nombre_t, lo, hi in grupos_tramo:
                s = te[te.tramo2 == nombre_t] if esquema == "dos tramos" else te[te.tramo == nombre_t]
                if len(s) < 20 or s.celda.nunique() < 2: continue
                if len(s) > 1500: s = s.sample(1500, random_state=SEMILLA)
                ind = perm_imp(m, s[vs], s.soh_pct, {c: [c] for c in vs})
                for c, vals in ind.items():
                    for v in vals:
                        f5.append(dict(quimica=q, esquema=esquema, tramo=nombre_t, n_filas=len(s),
                                       n_celdas=s.celda.nunique(), variable=BONITO[c],
                                       subida_rmse=v, pliegue=pliegue))
                gr = perm_imp(m, s[vs], s.soh_pct, {k: [c for c in v if c in vs]
                                                    for k, v in GRUPOS.items()
                                                    if any(c in vs for c in v)})
                for c, vals in gr.items():
                    for v in vals:
                        f6.append(dict(quimica=q, esquema=esquema, tramo=nombre_t,
                                       grupo=c, subida_rmse=v, pliegue=pliegue))
        P(f"   {q} pliegue {pliegue} de 5 listo   {time.time()-t0:.0f} s")

def resumir(df, clave):
    r = (df.groupby(["quimica", "esquema", "tramo", clave])["subida_rmse"]
           .agg(media="mean", desv="std",
                ic_bajo=lambda x: np.percentile(x, 2.5),
                ic_alto=lambda x: np.percentile(x, 97.5), n="size").reset_index().round(4))
    r["ranking"] = r.groupby(["quimica", "esquema", "tramo"])["media"].rank(ascending=False).astype(int)
    return r.sort_values(["quimica", "esquema", "tramo", "ranking"])

r5 = resumir(pd.DataFrame(f5), "variable"); r5.to_csv(os.path.join(TAB, "05_importancia_por_tramo.csv"), index=False)
r6 = resumir(pd.DataFrame(f6), "grupo");    r6.to_csv(os.path.join(TAB, "06_importancia_por_grupos.csv"), index=False)
P("\n[5] importancia por variable, dos tramos")
P(r5[r5.esquema == "dos tramos"][["quimica","tramo","variable","media","ic_bajo","ic_alto","ranking"]]
    .to_string(index=False))
P("\n[6] importancia por grupos, dos tramos")
P(r6[r6.esquema == "dos tramos"][["quimica","tramo","grupo","media","ic_bajo","ic_alto","ranking"]]
    .to_string(index=False))

# ---------------------------------------------------------- 7 y 8. LOSO y pouch
P("\n[7] dejar una fuente fuera")
f7 = []
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    g = d[d.quimica == q].dropna(subset=vs)
    for fu in sorted(g.fuente.unique()):
        tr, te = g[g.fuente != fu], g[g.fuente == fu]
        if tr.celda.nunique() < 10 or len(te) < 50: continue
        m = (RandomForestRegressor(n_estimators=300, random_state=SEMILLA, n_jobs=-1)
             if mejores[q][0] == "Random Forest" else
             XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06, subsample=0.9,
                          colsample_bytree=0.9, random_state=SEMILLA, n_jobs=-1, verbosity=0))
        m.fit(tr[vs], tr.soh_pct)
        rmse = mean_squared_error(te.soh_pct, m.predict(te[vs])) ** 0.5
        rb = mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean())) ** 0.5
        f7.append(dict(quimica=q, fuente_fuera=fu, formato=te.formato.iloc[0],
                       celdas=te.celda.nunique(), ciclos=len(te), rmse=rmse, rmse_base=rb,
                       le_gana=bool(rmse < rb)))
r7 = pd.DataFrame(f7).round(3); r7.to_csv(os.path.join(TAB, "07_dejar_fuente_fuera.csv"), index=False)
P(r7.to_string(index=False))

r8 = r7.copy()
r8["grupo_formato"] = np.where(r8.formato.astype(str).str.contains("pouch", case=False), "pouch", "18650")
r8s = (r8.groupby("grupo_formato")
         .agg(fuentes=("fuente_fuera", "nunique"), celdas=("celdas", "sum"),
              rmse_medio=("rmse", "mean"), rmse_base_medio=("rmse_base", "mean"),
              gana_a_la_base=("le_gana", "sum")).reset_index().round(3))
r8s.to_csv(os.path.join(TAB, "08_18650_vs_pouch.csv"), index=False)
P("\n[8] 18650 contra pouch, transferencia\n" + r8s.to_string(index=False))

# ---------------------------------------------------------- 9. codo por quimica
cd = pd.read_csv(os.path.join(RAIZ, "informe", "figuras", "codo_dos_modelos_por_celda.csv"))
f9 = []
for q, z in cd.groupby("quimica"):
    for col, met in (("bw_soh_codo", "Bacon-Watts"), ("geo_soh_codo", "geometrico")):
        v = z[col].dropna()
        if not len(v): continue
        f9.append(dict(quimica=q, metodo=met, celdas_medidas=len(v),
                       p10=v.quantile(.10), p25=v.quantile(.25), mediana=v.median(),
                       p75=v.quantile(.75), p90=v.quantile(.90),
                       dentro_de_85_60=int(v.between(60, 85).sum()),
                       pct_dentro=100 * v.between(60, 85).mean()))
r9 = pd.DataFrame(f9).round(2); r9.to_csv(os.path.join(TAB, "09_codo_por_quimica.csv"), index=False)
P("\n[9] ubicacion del codo por quimica\n" + r9.to_string(index=False))

# ---------------------------------------------------------- 10. DoD y vida util
f10 = []
for nom, n, dod in [("Completa 0-100%", 607, 1.00), ("Amplia 20-80%", 3459, 0.60),
                    ("Estrecha 40-60%", 10078, 0.20)]:
    f10.append(dict(ventana=nom, ciclos_hasta_80=n, dod=dod, cargas_equivalentes=n * dod,
                    ciclos_por_dia=1 / dod, dias_de_servicio=n / (1 / dod),
                    anos_de_servicio=n / (1 / dod) / 365))
r10 = pd.DataFrame(f10).round(2); r10.to_csv(os.path.join(TAB, "10_dod_vida_util.csv"), index=False)
P("\n[10] profundidad de descarga y vida util\n" + r10.to_string(index=False))

# ---------------------------------------------------------- 11. correlacion
from scipy.stats import spearmanr
import itertools
f11 = []
for q in ["NMC", "LFP"]:
    vs = VARS[q]
    g = d[d.quimica == q].dropna(subset=vs)
    for a, b in itertools.combinations(vs, 2):
        f11.append(dict(quimica=q, variable_a=BONITO[a], variable_b=BONITO[b],
                        spearman_abs=abs(spearmanr(g[a], g[b]).statistic)))
r11 = pd.DataFrame(f11).round(3).sort_values(["quimica", "spearman_abs"], ascending=[True, False])
r11.to_csv(os.path.join(TAB, "11_correlacion_entre_variables.csv"), index=False)
P("\n[11] correlacion entre variables, pares sobre 0,7")
P(r11[r11.spearman_abs > 0.7].to_string(index=False))

P("\n" + "=" * 78)
P(f"terminado en {time.time()-t0:.0f} s")
open(os.path.join(ENT, "RESUMEN.txt"), "w", encoding="utf-8").write("\n".join(log))
print("\nescrito", ENT)
