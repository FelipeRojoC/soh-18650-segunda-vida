# -*- coding: utf-8 -*-
"""
Busca el codo DENTRO de la ventana 85-60 de SoH, que es lo que define los tramos.
El codo global ya se midio y cae cerca de 92%, fuera de la ventana. Aqui se pregunta
otra cosa, si dentro de la ventana hay un segundo punto de aceleracion.

Las cuatro funciones de ajuste son las mismas de informe/codo_dos_modelos.py
(Bacon-Watts y el geometrico de Satopaa), copiadas sin cambios de formula.

Salida proyecto/salida_pouch/codo_en_ventana_por_celda.csv
"""
import warnings; warnings.filterwarnings("ignore")
import os, glob
import numpy as np, pandas as pd
from scipy.optimize import least_squares

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [os.path.join(RAIZ, "salida_notebook", "ciclos"),
        os.path.join(RAIZ, "proyecto", "salida_pouch", "ciclos_lg")]
OUT = os.path.join(RAIZ, "proyecto", "salida_pouch", "codo_en_ventana_por_celda.csv")

VENT = (60.0, 85.0)
MIN_CICLOS = 30
Q, TOL = 0.03, 0.02
INT = (0.08, 0.92)
RAZON = 1.5

def suaviza(y, v=5):
    s = pd.Series(y)
    return s.rolling(v, center=True, min_periods=1).median().rolling(v, center=True, min_periods=1).mean().values

def pendientes(x, y, xc):
    a, b = x <= xc, x >= xc
    if a.sum() < 4 or b.sum() < 4: return np.nan, np.nan
    return np.polyfit(x[a], y[a], 1)[0], np.polyfit(x[b], y[b], 1)[0]

def valida(x, y, xc):
    if not np.isfinite(xc) or not (INT[0] < xc < INT[1]): return False
    s1, s2 = pendientes(x, y, xc)
    if not np.isfinite(s1) or not np.isfinite(s2) or s2 >= 0: return False
    return abs(s2) > RAZON * abs(s1) if s1 < 0 else True

def bw_simple(p, x):
    a0, a1, a2, x1 = p
    return a0 + a1 * (x - x1) + a2 * (x - x1) * np.tanh((x - x1) / Q)

def ajusta_bw(x, y):
    s = np.polyfit(x, y, 1)[0]; mejor = None
    for x1_0 in (0.3, 0.45, 0.6, 0.75, 0.85):
        try:
            r = least_squares(lambda p: bw_simple(p, x) - y, [y.mean(), s, s * 0.5, x1_0],
                              bounds=([-np.inf]*3 + [0.05], [np.inf]*3 + [0.95]), max_nfev=600)
            if mejor is None or r.cost < mejor.cost: mejor = r
        except Exception: pass
    return np.nan if mejor is None else float(mejor.x[3])

def ajusta_geo(x, y):
    yn = (y - y.min()) / max(1e-9, y.max() - y.min())
    xn = (x - x.min()) / max(1e-9, x.max() - x.min())
    d = yn - (yn[0] + (yn[-1] - yn[0]) * xn)
    m = (xn > 0.03) & (xn < 0.97)
    if not m.any() or d[m].max() <= 0: return np.nan
    return float(xn[m][np.argmax(d[m])])

filas = []
archivos = sorted(sum([glob.glob(os.path.join(d, "*.csv")) for d in DIRS], []))
for f in archivos:
    try:
        d = pd.read_csv(f, usecols=lambda c: c in
                        ("quimica", "fuente", "celda", "ciclo", "soh_pct"))
    except Exception:
        continue
    if d.empty or "soh_pct" not in d: continue
    celda = str(d.celda.iloc[0])
    if "Batch-5" in celda or "Batch-6" in celda: continue
    d = d.dropna(subset=["soh_pct"]).sort_values("ciclo")
    d = d[(d.soh_pct >= VENT[0]) & (d.soh_pct <= VENT[1])]
    if len(d) < MIN_CICLOS: continue
    xc = d.ciclo.values.astype(float); yc = d.soh_pct.values.astype(float)
    ys = suaviza(yc)
    ix = np.linspace(0, len(xc) - 1, min(len(xc), 400)).astype(int)
    x, y = xc[ix], ys[ix]
    rng = x.max() - x.min()
    if rng <= 0: continue
    xn = (x - x.min()) / rng
    soh = lambda c: float(np.interp(c, xc, ys))
    r = {}
    for nom, xk in (("bw", ajusta_bw(xn, y)), ("geo", ajusta_geo(x, y))):
        ok = valida(xn, y, xk)
        r[nom + "_soh_codo"] = soh(x.min() + xk * rng) if ok else np.nan
        r[nom + "_ok"] = bool(ok)
    filas.append(dict(quimica=d.quimica.iloc[0], fuente=d.fuente.iloc[0], celda=celda,
                      n_en_ventana=len(d), soh_max=float(yc.max()), soh_min=float(yc.min()), **r))

t = pd.DataFrame(filas)
t.to_csv(OUT, index=False)
pd.set_option("display.width", 200)
print(f"celdas con al menos {MIN_CICLOS} ciclos dentro de la ventana   {len(t)}")
print(t.groupby("quimica").size().to_string())
print()
for nom, et in (("bw", "Bacon-Watts"), ("geo", "Geometrico")):
    print(f"--- {et}, codo DENTRO de la ventana ---")
    g = t.groupby("quimica").apply(lambda z: pd.Series({
        "celdas": len(z),
        "con codo": int(z[nom + "_ok"].sum()),
        "% con codo": round(100 * z[nom + "_ok"].mean(), 1),
        "p10": z[nom + "_soh_codo"].quantile(.10),
        "p25": z[nom + "_soh_codo"].quantile(.25),
        "mediana": z[nom + "_soh_codo"].median(),
        "p75": z[nom + "_soh_codo"].quantile(.75),
        "p90": z[nom + "_soh_codo"].quantile(.90)}), include_groups=False).round(1)
    print(g.to_string()); print()
print("--- mediana por fuente, Bacon-Watts ---")
print(t.groupby(["quimica", "fuente"]).apply(lambda z: pd.Series({
    "celdas": len(z), "con codo": int(z.bw_ok.sum()),
    "mediana codo": z.bw_soh_codo.median()}), include_groups=False).round(1).to_string())
amb = t[t.bw_ok & t.geo_ok]
if len(amb):
    print(f"\nlos dos modelos coinciden en {len(amb)} celdas, diferencia mediana "
          f"{(amb.bw_soh_codo - amb.geo_soh_codo).abs().median():.1f} puntos")
print(f"\ntabla  {OUT}")
