# -*- coding: utf-8 -*-
"""Prueba: normalizar las variables, reduce el error al pasar de un laboratorio a otro?

Se entrena con Sandia NMC y se evalua en XJTU. Son laboratorios distintos,
celdas distintas (LG 18650HG2 de 3,0 Ah contra LISHEN de 2,0 Ah) y protocolos
distintos. Es justo el salto que hoy falla.

Dos versiones de las mismas variables:
  ABSOLUTAS      energia en Wh y voltajes en V, tal cual vienen
  ADIMENSIONALES energia como fraccion de la nominal, voltajes como posicion
                 dentro de la ventana de la quimica

Si el error de la version adimensional es mucho menor, la hipotesis se sostiene.
"""
import pandas as pd, numpy as np, glob, os, csv
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error

D = "/Users/felipoto/Desktop/BASE DE DATOS/descargas"
V_MIN, V_MAX = 2.5, 4.2        # ventana de la quimica NMC
V_NOM = 3.7

def soh_limpio(q, nominal):
    s = 100.0 * pd.Series(q).dropna() / nominal
    s = s[(s >= 20) & (s <= 110)]
    if len(s) < 20: return None
    return s.rolling(15, center=True, min_periods=5).median().dropna()

# ---------------------------------------------------------------- SANDIA NMC
meta = {x["cell_id"]: x for x in csv.DictReader(open(f"{D}/01_Sandia_National_Labs/csv/_celdas_metadata.csv"))}
filas = []
for f in glob.glob(f"{D}/01_Sandia_National_Labs/csv/*decaimiento*.csv"):
    base = os.path.basename(f).split("__")[0]
    k = [x for x in meta if x.replace("/", "-") == base]
    if not k: continue
    m = meta[k[0]]
    if m["cathode"] != "NMC": continue
    if not (m["soc_min"] == "0" and m["soc_max"] == "100"): continue   # solo descarga completa
    d = pd.read_csv(f)
    piv = {}
    for serie in ["ah_d", "e_c", "e_d"]:
        a = d[d.series.str.startswith(serie)].sort_values("cycle_index")
        piv[serie] = pd.Series(pd.to_numeric(a.value, errors="coerce").values,
                               index=a.cycle_index.values)
    fv = f.replace("decaimiento_capacidad_energia", "voltaje_max_min")
    if not os.path.exists(fv): continue
    dv = pd.read_csv(fv)
    for serie in ["v_c_mean", "v_d_mean"]:
        a = dv[dv.series.str.startswith(serie)].sort_values("cycle_index")
        piv[serie] = pd.Series(pd.to_numeric(a.value, errors="coerce").values,
                               index=a.cycle_index.values)
    g = pd.DataFrame(piv).dropna()
    s = soh_limpio(g["ah_d"], 3.0)
    if s is None: continue
    g = g.loc[g.index.intersection(s.index)]
    g["soh"] = s.loc[g.index]
    g["celda"] = base; g["nominal"] = 3.0; g["fuente"] = "Sandia"
    filas.append(g.reset_index(drop=True))
sandia = pd.concat(filas, ignore_index=True)

# ------------------------------------------------------------------- XJTU
filas = []
for f in sorted(glob.glob(f"{D}/04_XJTU/csv/ciclos/*.csv")):
    cel = os.path.basename(f)[:-4]
    if "Batch-5" in cel or "Batch-6" in cel: continue        # lotes excluidos
    d = pd.read_csv(f)
    g = pd.DataFrame({
        "ah_d": pd.to_numeric(d["discharge_capacity_Ah"], errors="coerce"),
        "e_c":  pd.to_numeric(d["charge_power_Wh"], errors="coerce"),
        "e_d":  pd.to_numeric(d["discharge_power_Wh"], errors="coerce"),
        "v_c_mean": pd.to_numeric(d["charge_mean_voltage"], errors="coerce"),
        "v_d_mean": pd.to_numeric(d["discharge_mean_voltage"], errors="coerce"),
    }).dropna()
    s = soh_limpio(g["ah_d"], 2.0)
    if s is None: continue
    g = g.loc[g.index.intersection(s.index)]
    g["soh"] = s.loc[g.index]
    g["celda"] = cel; g["nominal"] = 2.0; g["fuente"] = "XJTU"
    filas.append(g.reset_index(drop=True))
xjtu = pd.concat(filas, ignore_index=True)

print(f"Sandia NMC  {sandia.celda.nunique():>3} celdas  {len(sandia):>7,} filas")
print(f"XJTU        {xjtu.celda.nunique():>3} celdas  {len(xjtu):>7,} filas")

def variables(df, modo):
    x = pd.DataFrame(index=df.index)
    if modo == "absolutas":
        x["energia_carga_Wh"]    = df.e_c
        x["energia_descarga_Wh"] = df.e_d
        x["v_medio_carga_V"]     = df.v_c_mean
        x["v_medio_descarga_V"]  = df.v_d_mean
        x["polarizacion_V"]      = df.v_c_mean - df.v_d_mean
    else:
        wh_nom = df.nominal * V_NOM
        x["energia_carga_rel"]    = df.e_c / wh_nom
        x["energia_descarga_rel"] = df.e_d / wh_nom
        x["v_medio_carga_norm"]   = (df.v_c_mean - V_MIN) / (V_MAX - V_MIN)
        x["v_medio_descarga_norm"]= (df.v_d_mean - V_MIN) / (V_MAX - V_MIN)
        x["polarizacion_norm"]    = (df.v_c_mean - df.v_d_mean) / (V_MAX - V_MIN)
    return x

print(f"\n{'':22}{'error dentro de Sandia':>24}{'error en XJTU':>16}{'cuantas veces peor':>20}")
print("-" * 82)
resultados = {}
for modo in ["absolutas", "adimensionales"]:
    Xs, ys, gs = variables(sandia, modo), sandia.soh, sandia.celda
    # referencia: particion por celda dentro de Sandia
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=7).split(Xs, ys, groups=gs))
    m = RandomForestRegressor(n_estimators=250, min_samples_leaf=5, random_state=7, n_jobs=-1)
    m.fit(Xs.iloc[tr], ys.iloc[tr])
    err_int = mean_absolute_error(ys.iloc[te], m.predict(Xs.iloc[te]))
    # transferencia: entrenar con TODA Sandia, evaluar en XJTU
    m2 = RandomForestRegressor(n_estimators=250, min_samples_leaf=5, random_state=7, n_jobs=-1)
    m2.fit(Xs, ys)
    err_ext = mean_absolute_error(xjtu.soh, m2.predict(variables(xjtu, modo)))
    resultados[modo] = (err_int, err_ext)
    print(f"{modo:22}{err_int:>20.2f} pts{err_ext:>12.2f} pts{err_ext/err_int:>18.1f}x")
print("-" * 82)
a, b = resultados["absolutas"], resultados["adimensionales"]
print(f"\nEl error de transferencia pasa de {a[1]:.2f} a {b[1]:.2f} puntos de SoH")
print(f"Mejora de {a[1]/b[1]:.1f} veces" if b[1] < a[1] else "NO mejora")
