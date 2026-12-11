# -*- coding: utf-8 -*-
"""
Mide el candidato C del protocolo de normalizacion y lo compara con el B actual.

B, el vigente. Cada variable tal como sale, con las adimensionales ya divididas por la placa.
C1, referencia de recepcion. Cada variable de senal dividida por la mediana de los primeros
    cinco ciclos validos del registro de esa misma celda.
C2, misma idea pero con la referencia tomada en los primeros cinco ciclos DENTRO de la ventana,
    que es lo que de verdad podria hacer un laboratorio con una celda de segunda vida.

Regla de decision fijada en PROTOCOLO_NORMALIZACION.md antes de correr esto.
  Gana el menor error en el PEOR caso de dejar una fuente fuera.
  Empate dentro de 0,3 puntos, gana el mas simple en el orden A, B, C.
  Se descarta el candidato cuyo error interno sea mas de 1,5 veces el del mejor.

Salida informe/RESULTADO_CANDIDATO_C.txt
"""
import warnings; warnings.filterwarnings("ignore")
import os, glob
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_squared_error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [os.path.join(RAIZ, "salida_notebook", "ciclos"),
        os.path.join(RAIZ, "proyecto", "salida_pouch", "ciclos_lg")]
SALIDA = os.path.join(RAIZ, "informe", "RESULTADO_CANDIDATO_C.txt")

SENAL = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
         "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac"]
COND = ["temperatura_C", "c_rate_carga"]
NUEVE = SENAL + COND
N_REF = 5

lineas = []
def P(s=""):
    lineas.append(s); print(s, flush=True)

d = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal.csv"), low_memory=False)
d = d.dropna(subset=NUEVE + ["soh_pct"]).copy()

# ---------------------------------------------------- referencias por celda
refs_reg, refs_ven = {}, {}
for f in sorted(sum([glob.glob(os.path.join(x, "*.csv")) for x in DIRS], [])):
    try:
        c = pd.read_csv(f)
    except Exception:
        continue
    if c.empty or "celda" not in c: continue
    celda = str(c.celda.iloc[0])
    c = c.sort_values("ciclo")
    disp = [v for v in SENAL if v in c.columns]
    if not disp: continue
    reg = c.dropna(subset=disp).head(N_REF)
    if len(reg): refs_reg[celda] = reg[disp].median().to_dict()
    if "soh_pct" in c:
        ven = c[(c.soh_pct <= 85) & (c.soh_pct >= 60)].dropna(subset=disp).head(N_REF)
        if len(ven): refs_ven[celda] = ven[disp].median().to_dict()

P(f"celdas con referencia del registro completo   {len(refs_reg)}")
P(f"celdas con referencia dentro de la ventana    {len(refs_ven)}")

def aplica(df, refs, etq):
    """Divide por la referencia de la celda solo las variables que tienen referencia.
    q_cv_frac no esta en los resumenes por ciclo, asi que se deja como esta, y ya es
    una fraccion. Lo mismo con cualquier variable con cobertura menor al 50% de celdas."""
    out = df.copy()
    celdas = out["celda"].unique()
    normalizadas, omitidas = [], []
    for v in SENAL:
        cob = np.mean([v in (refs.get(c) or {}) for c in celdas])
        if cob < 0.5:
            omitidas.append(f"{v} ({cob*100:.0f}%)"); continue
        base = out["celda"].map(lambda c: (refs.get(c) or {}).get(v, np.nan)).replace(0, np.nan)
        out[v] = out[v] / base
        normalizadas.append(v)
    antes = len(out)
    out = out.replace([np.inf, -np.inf], np.nan).dropna(subset=NUEVE)
    P(f"{etq}  normaliza {len(normalizadas)} variables   omite {', '.join(omitidas) or 'ninguna'}")
    P(f"{etq}  filas utilizables {len(out)} de {antes}  "
      f"celdas {out.celda.nunique()}  fuentes {out.fuente.nunique()}")
    return out

P("")
CONJ = {"B, el vigente": d,
        "C1, referencia del primer ciclo del registro": aplica(d, refs_reg, "C1"),
        "C2, referencia del primer ciclo en ventana": aplica(d, refs_ven, "C2")}

def loso(df, q):
    g = df[df.quimica == q]
    filas = []
    for fu in sorted(g.fuente.unique()):
        tr, te = g[g.fuente != fu], g[g.fuente == fu]
        if tr.celda.nunique() < 10 or len(te) < 50: continue
        m = RandomForestRegressor(n_estimators=200, random_state=7, n_jobs=-1)
        m.fit(tr[NUEVE], tr["soh_pct"])
        rmse = mean_squared_error(te["soh_pct"], m.predict(te[NUEVE])) ** 0.5
        base = mean_squared_error(te["soh_pct"],
                                  np.full(len(te), tr["soh_pct"].mean())) ** 0.5
        filas.append((fu, len(te), rmse, base))
    return filas

def interno(df, q):
    g = df[df.quimica == q]
    if g.celda.nunique() < 5:
        return float("nan")
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=7)
    itr, ite = next(gss.split(g, groups=g["celda"]))
    tr, te = g.iloc[itr], g.iloc[ite]
    assert not set(tr.celda) & set(te.celda)
    m = RandomForestRegressor(n_estimators=200, random_state=7, n_jobs=-1)
    m.fit(tr[NUEVE], tr["soh_pct"])
    return mean_squared_error(te["soh_pct"], m.predict(te[NUEVE])) ** 0.5

resumen = []
for nom, df in CONJ.items():
    P("")
    P("=" * 74)
    P(nom)
    peor = 0.0
    for q in ["NMC", "LFP"]:
        ri = interno(df, q)
        P(f"  {q}  error interno, particion por celda   {ri:.2f}")
        if not np.isfinite(ri):
            P(f"  {q}  sin celdas suficientes, se omite"); continue
        P(f"  {'fuente fuera':<16}{'ciclos':>8}{'modelo':>9}{'base':>9}   resultado")
        for fu, n, rmse, base in loso(df, q):
            peor = max(peor, rmse)
            P(f"  {fu:<16}{n:>8}{rmse:>9.2f}{base:>9.2f}   "
              f"{'le gana' if rmse < base else 'NO le gana'}")
        resumen.append((nom, q, ri))
    P(f"  PEOR CASO sobre fuente dejada fuera   {peor:.2f}")
    resumen.append((nom, "peor", peor))

P("")
P("=" * 74)
P("RESUMEN FRENTE A LA REGLA DE DECISION")
tab = {}
for nom, k, v in resumen:
    tab.setdefault(nom, {})[k] = v
P(f"{'candidato':<46}{'interno NMC':>12}{'interno LFP':>12}{'peor caso':>11}")
for nom, r in tab.items():
    P(f"{nom:<46}{r.get('NMC', float('nan')):>12.2f}"
      f"{r.get('LFP', float('nan')):>12.2f}{r.get('peor', float('nan')):>11.2f}")
mejor = min(tab.items(), key=lambda kv: kv[1].get("peor", 1e9))
P("")
P(f"Menor error en el peor caso   {mejor[0]}  con {mejor[1]['peor']:.2f} puntos")
otros = [(n, r) for n, r in tab.items() if n != mejor[0]]
for n, r in otros:
    dif = r["peor"] - mejor[1]["peor"]
    P(f"  {n} queda {dif:+.2f} puntos por detras"
      + ("   empate dentro de 0,3, gana el mas simple" if abs(dif) <= 0.3 else ""))
P("")
for q in ["NMC", "LFP"]:
    mi = min(r[q] for r in tab.values())
    for n, r in tab.items():
        if r[q] > 1.5 * mi:
            P(f"DESCARTADO por error interno, {n} en {q}, {r[q]:.2f} contra {mi:.2f} del mejor")

open(SALIDA, "w", encoding="utf-8").write("\n".join(lineas))
P("")
P(f"escrito {SALIDA}")
