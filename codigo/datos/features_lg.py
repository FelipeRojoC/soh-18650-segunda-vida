# -*- coding: utf-8 -*-
"""Calcula para LG E71A las MISMAS nueve variables del dataset principal.

POR QUE EXISTE ESTE ARCHIVO
---------------------------
El esquema que habia escrito para las fuentes pouch (`lectores_pouch.py`)
entrega capacidad de carga, energia y profundidad de descarga. Al medirlo el
25-11 resulto que casi nada de eso sirve como entrada del modelo:

  - `dod_pct` era 100*q_descarga/nominal, o sea la MISMA formula del SoH.
    Correlacion de 0,996 a 0,998 dentro de la celda. Era fuga del objetivo.
  - `v_fin_carga_norm`, `v_fin_descarga_norm` y `polarizacion_norm` son
    practicamente constantes, con coeficiente de variacion de 0,27 %, 0,41 %
    y casi cero, porque el protocolo tiene cortes de voltaje fijos.
  - `capacidad_carga_rel`, `energia_carga_rel` y `energia_descarga_rel` son
    la misma fuga que el proyecto ya habia excluido para las 18650.

Y ninguna de las nueve variables que el dataset principal si usa estaba en
ese esquema. Asi que LG no habria podido entrar al modelo.

QUE HACE
--------
Lee los cinco archivos crudos de LG y aplica las definiciones EXACTAS del
notebook de la ETL y del script de variables adimensionales, no una copia.
Las saca ejecutando esas celdas, igual que hace
`consulta_reunion/variables_adimensionales.py`, para que no se puedan
desincronizar. Si manana cambia la definicion de `razon_cv` en el notebook,
aqui cambia sola.

Salida, un CSV por celda en `proyecto/salida_pouch/ciclos_lg/`, con las
mismas columnas que los CSV de `salida_notebook/ciclos/`.

NO escribe en `salida_notebook/ciclos/` a proposito. Si esos archivos
quedaran ahi, la proxima corrida del notebook incluiria LG sin que nadie lo
decida. Para incorporarlo hay que copiarlos a mano o agregar la fuente a la
ETL, y eso lo decide Felipe.

Lee por trozos de dos millones de filas porque los cinco archivos suman unos
64 millones y el mas grande pesa 3 GB. Los archivos vienen ordenados por
tiempo y por ciclo, lo que esta verificado, asi que un ciclo no se parte.

Para correrlo:
    python3 proyecto/features_lg.py            # las cinco celdas
    python3 proyecto/features_lg.py rc06       # una sola
"""
import json, os, sys, time, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
CRUDO = f"{RAIZ}/descargas/11_LG_E71A_pouch/raw"
SALIDA = f"{RAIZ}/proyecto/salida_pouch/ciclos_lg"
os.makedirs(SALIDA, exist_ok=True)

FUENTE = "LG-E71A"
QUIMICA = "NMC"
NOMINAL_AH = 69.5                      # placa del fabricante, celda E71A

# --- definiciones tomadas del notebook, no copiadas ---
_nb = json.load(open(f"{RAIZ}/ETL_CP_FelipeRojo.ipynb", encoding="utf-8"))
_src = lambda i: "".join(_nb["cells"][i]["source"])
G = {"display": lambda x: None}
# Se buscan por contenido y no por numero de celda, para que no se rompa si el
# notebook se reordena. Son la celda de constantes, la de features_ciclo y la
# de soh_celda.
_MARCAS = ("TOL_CV_V = ", "def features_ciclo", "def soh_celda")
for _marca in _MARCAS:
    _i = next((k for k, c in enumerate(_nb["cells"])
               if c["cell_type"] == "code" and _marca in "".join(c["source"])), None)
    if _i is None:
        raise RuntimeError(f"no se encontro '{_marca}' en el notebook de la ETL")
    exec(_src(_i), G)
features_ciclo = G["features_ciclo"]
soh_celda = G["soh_celda"]
TOL_CV_V, SALTO_MAX_S = G["TOL_CV_V"], G["SALTO_MAX_S"]

_COLS = {"Time (h)": "t_h", "Cycle Number": "ciclo", "Current (A)": "I_A",
         "Voltage (V)": "V", "Temperature (ºC)": "T_C"}
_TIPOS = {"Time (h)": "float64", "Cycle Number": "float64", "Current (A)": "float32",
          "Voltage (V)": "float32", "Temperature (ºC)": "float32"}


def ciclos_lg(ruta, filas_por_trozo=2_000_000):
    """Entrega (numero de ciclo, muestras de ese ciclo) sin cargar el archivo entero."""
    resto = None
    for ch in pd.read_csv(ruta, usecols=list(_COLS), dtype=_TIPOS, chunksize=filas_por_trozo):
        ch = ch.rename(columns=_COLS).dropna(subset=["t_h", "ciclo", "I_A", "V"])
        if ch.empty:
            continue
        ch["t_s"] = ch["t_h"] * 3600.0
        ch = ch[["ciclo", "t_s", "V", "I_A", "T_C"]]
        if resto is not None:
            ch = pd.concat([resto, ch], ignore_index=True)
        ultimo = ch["ciclo"].iloc[-1]          # el ciclo del final puede seguir en el trozo siguiente
        for ciclo, gr in ch[ch["ciclo"] != ultimo].groupby("ciclo", sort=True):
            yield int(ciclo), gr
        resto = ch[ch["ciclo"] == ultimo]
    if resto is not None and len(resto):
        for ciclo, gr in resto.groupby("ciclo", sort=True):
            yield int(ciclo), gr


def adimensionales(x):
    """c_rate_carga, q_cv_frac y dvdq_norm, con la formula de
    consulta_reunion/variables_adimensionales.py."""
    t, V, I = x["t_s"].to_numpy(), x["V"].to_numpy(float), x["I_A"].to_numpy(float)
    car = I > 0
    if car.sum() < 10:
        return {}
    tc, Vc, Ic = t[car], V[car], I[car]
    cv = Vc >= Vc.max() - TOL_CV_V
    cc = ~cv
    if cc.sum() < 4:
        return {}
    icc = float(np.median(Ic[cc]))
    if icc == 0:
        return {}
    dv = np.gradient(Vc[cc], tc[cc])
    r = {"c_rate_carga": icc / NOMINAL_AH,
         "dvdq_norm": float(np.nanmean(dv)) * NOMINAL_AH * 3600.0 / icc}
    if cv.sum() > 1:
        d = np.diff(tc[cv]); im = 0.5 * (Ic[cv][1:] + Ic[cv][:-1]); ok = d <= SALTO_MAX_S
        r["q_cv_frac"] = float((im * d)[ok].sum()) / 3600.0 / NOMINAL_AH
    return r


def procesar(ruta):
    cel = os.path.basename(ruta).replace("_reduced.csv", "")
    filas = []
    for ciclo, x in ciclos_lg(ruta):
        f = features_ciclo(x, QUIMICA)
        if "aux_cap_descarga_Ah" not in f:
            continue
        f.update(adimensionales(x))
        # tasa de descarga, para dejarla igual que el resto del proyecto
        I = x["I_A"].to_numpy(float)
        neg = I < 0
        if neg.sum():
            f["c_rate_descarga"] = abs(float(np.median(I[neg]))) / NOMINAL_AH
        f["ciclo"] = ciclo
        filas.append(f)
    if not filas:
        print(f"  {cel}: sin ciclos utiles"); return None
    df = pd.DataFrame(filas)
    df.insert(0, "celda", cel); df.insert(0, "fuente", FUENTE); df.insert(0, "quimica", QUIMICA)
    df["formato"] = "pouch automotriz"
    df["temperatura_consigna_C"] = np.nan      # LG la mide, no la fija
    df["dod"] = 1.0                            # ventana completa 2,5 a 4,2 V, verificado
    df = soh_celda(df, NOMINAL_AH)
    df.to_csv(f"{SALIDA}/{FUENTE}__{cel}.csv", index=False)
    v = df[df["soh_pct"].notna()]
    dentro = df[df["en_ventana"].fillna(False)]
    print(f"  {cel:<6} {len(df):>5} ciclos | SoH {v.soh_pct.max():5.1f} -> {v.soh_pct.min():5.1f} %"
          f" | en ventana 85-60 {len(dentro):>4} | razon_cv {df.razon_cv.notna().mean()*100:3.0f}%"
          f" | q_cv_frac {df.q_cv_frac.notna().mean()*100:3.0f}%", flush=True)
    return df


def main(solo=None):
    import glob
    t0, partes = time.time(), []
    rutas = sorted(glob.glob(f"{CRUDO}/*_reduced.csv"))
    if solo:
        rutas = [r for r in rutas if solo in r]
    print(f"=== LG E71A, nueve variables del dataset principal ({len(rutas)} celdas) ===", flush=True)
    for r in rutas:
        try:
            d = procesar(r)
            if d is not None:
                partes.append(d)
        except Exception as e:
            print(f"  ERROR en {os.path.basename(r)}: {type(e).__name__} {e}", flush=True)
    if not partes:
        print("no se genero nada"); return
    g = pd.concat(partes, ignore_index=True)
    g.to_csv(f"{SALIDA}/LG_E71A_todas.csv", index=False)
    NUEVE = ["voltaje_medio_descarga_V", "voltaje_min_V", "tiempo_fase_cv_s", "razon_cv",
             "pendiente_dvdt_media", "pendiente_dvdt_max", "temperatura_media_C",
             "c_rate_carga", "q_cv_frac"]
    d = g[g["en_ventana"].fillna(False)]
    print(f"\ntiempo {time.time()-t0:.0f} s | {len(g)} ciclos | {len(d)} dentro de 85 a 60 %")
    print("\nlas nueve variables dentro de la ventana")
    print(pd.DataFrame({
        "llenas_%": (100 * d[NUEVE].notna().mean()).round(1),
        "media": d[NUEVE].mean().round(4),
        "cv_%": (100 * d[NUEVE].std() / d[NUEVE].mean().abs()).round(2),
        "rho_con_soh": [d[c].corr(d["soh_pct"], method="spearman").round(3) for c in NUEVE],
    }).to_string())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
