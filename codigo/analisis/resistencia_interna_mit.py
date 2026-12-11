# -*- coding: utf-8 -*-
"""
Extrae la resistencia interna por ciclo de MIT-Stanford y prueba si aporta.
Salida proyecto/salida_pouch/resistencia_mit_por_ciclo.csv
       informe/RESULTADO_RESISTENCIA_INTERNA.txt
"""
import os, glob, sys
import numpy as np, pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSVS = sorted(glob.glob(os.path.join(RAIZ, "descargas", "02_MIT_Stanford_TRI", "csv", "*.csv")))
OUT  = os.path.join(RAIZ, "proyecto", "salida_pouch", "resistencia_mit_por_ciclo.csv")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

if not os.path.exists(OUT):
    filas = []
    for i, f in enumerate(CSVS, 1):
        celda = os.path.splitext(os.path.basename(f))[0]
        try:
            trozos = pd.read_csv(f, usecols=["Cycle_Index", "Internal_Resistance"],
                                 dtype={"Cycle_Index": "float64", "Internal_Resistance": "float64"},
                                 chunksize=3_000_000, on_bad_lines="skip")
            acc = []
            for ch in trozos:
                ch = ch.dropna()
                ch = ch[(ch["Internal_Resistance"] > 0) & (ch["Internal_Resistance"] < 1)]
                if len(ch):
                    acc.append(ch)
            if not acc:
                print(f"[{i}/{len(CSVS)}] {celda} sin resistencia util", flush=True)
                continue
            g = pd.concat(acc).groupby("Cycle_Index")["Internal_Resistance"].median()
            filas.append(pd.DataFrame({"celda": celda, "ciclo": g.index.astype("int64"),
                                       "r_interna_ohm": g.values}))
            print(f"[{i}/{len(CSVS)}] {celda}  {len(g)} ciclos", flush=True)
        except Exception as e:
            print(f"[{i}/{len(CSVS)}] {celda} ERROR {e}", flush=True)
    if not filas:
        sys.exit("no se extrajo nada")
    pd.concat(filas, ignore_index=True).to_csv(OUT, index=False)
    print("escrito", OUT, flush=True)

# ------------------------------------------------------------------ prueba
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_squared_error, r2_score

NUEVE = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
         "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac",
         "temperatura_C", "c_rate_carga"]

d = pd.read_csv(os.path.join(RAIZ, "salida_notebook", "datasetglobal.csv"), low_memory=False)
d = d[d["fuente"] == "MIT-Stanford"].copy()
r = pd.read_csv(OUT)
d = d.merge(r, on=["celda", "ciclo"], how="left")

lineas = []
P = lambda s="": (lineas.append(s), print(s, flush=True))

P("Resistencia interna, prueba en MIT-Stanford (LFP)")
P("=" * 72)
P(f"ciclos en la ventana 85-60   {len(d)}")
P(f"celdas                       {d.celda.nunique()}")
cob = d["r_interna_ohm"].notna().mean() * 100
P(f"ciclos con resistencia       {d['r_interna_ohm'].notna().sum()}  ({cob:.1f}%)")
if d["r_interna_ohm"].notna().sum():
    v = d["r_interna_ohm"].dropna()
    P(f"rango                        {v.min()*1000:.2f} a {v.max()*1000:.2f} mOhm, mediana {v.median()*1000:.2f}")

dd = d.dropna(subset=NUEVE + ["r_interna_ohm", "soh_pct"])
P(f"filas completas para la prueba  {len(dd)}  en {dd.celda.nunique()} celdas")

if dd.celda.nunique() < 10 or len(dd) < 300:
    P("")
    P("NO ALCANZA para una prueba valida. Se reporta solo la cobertura.")
else:
    # correlacion dentro de la celda
    from scipy.stats import spearmanr
    rs = []
    for c, g in dd.groupby("celda"):
        if g["r_interna_ohm"].nunique() > 2 and len(g) >= 15:
            rs.append(spearmanr(g["r_interna_ohm"], g["soh_pct"]).statistic)
    if rs:
        P("")
        P(f"correlacion de Spearman con el SoH dentro de la celda, mediana  {np.nanmedian(rs):.3f}"
          f"   (medida en {len(rs)} celdas)")

    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=7)
    itr, ite = next(gss.split(dd, groups=dd["celda"]))
    tr, te = dd.iloc[itr], dd.iloc[ite]
    assert not set(tr.celda) & set(te.celda)
    P("")
    P(f"particion por celda   entrena {tr.celda.nunique()} celdas / {len(tr)} ciclos"
      f"   prueba {te.celda.nunique()} celdas / {len(te)} ciclos")
    P("")
    P(f"{'conjunto de variables':<34}{'rmse':>8}{'r2':>9}")
    base = np.full(len(te), tr["soh_pct"].mean())
    P(f"{'Linea base (promedio)':<34}{mean_squared_error(te.soh_pct, base)**0.5:>8.3f}"
      f"{r2_score(te.soh_pct, base):>9.3f}")
    res = {}
    for nom, cols in [("Las nueve", NUEVE), ("Las nueve + resistencia", NUEVE + ["r_interna_ohm"]),
                      ("Solo resistencia", ["r_interna_ohm"])]:
        m = RandomForestRegressor(n_estimators=300, random_state=7, n_jobs=-1)
        m.fit(tr[cols], tr["soh_pct"])
        p = m.predict(te[cols])
        rmse = mean_squared_error(te["soh_pct"], p) ** 0.5
        res[nom] = rmse
        P(f"{nom:<34}{rmse:>8.3f}{r2_score(te['soh_pct'], p):>9.3f}")
    P("")
    mej = res["Las nueve"] - res["Las nueve + resistencia"]
    P(f"cambio al agregarla   {mej:+.3f} puntos de SoH"
      f"   ({100*mej/res['Las nueve']:+.1f}%)")
    P("APORTA" if mej > 0.05 else ("NO APORTA" if mej < 0.05 else "indiferente"))

P("")
P("Aviso. Solo MIT-Stanford entrega resistencia interna por ciclo entre las siete fuentes")
P("que entrenan, y es LFP. Para NMC no hay ninguna fuente con esta variable.")

with open(os.path.join(RAIZ, "informe", "RESULTADO_RESISTENCIA_INTERNA.txt"), "w",
          encoding="utf-8") as fh:
    fh.write("\n".join(x if isinstance(x, str) else "" for x in
                       [l[0] if isinstance(l, tuple) else l for l in lineas]))
