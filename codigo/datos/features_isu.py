# -*- coding: utf-8 -*-
"""Calcula para ISU-ILCC las variables del dataset principal.

Lee RPT_json.zip sin descomprimirlo entero, 251 archivos de unos 28 MB cada uno.
Cada celda trae 31 chequeos de caracterizacion, y cada chequeo trae las series
completas de carga y de descarga a C/5 con marca de tiempo, voltaje, corriente
y carga, muestreadas cada 5 segundos.

Usa las definiciones EXACTAS del notebook de la ETL, obtenidas ejecutando sus
celdas, igual que proyecto/features_lg.py, para que no se desincronicen.

QUE NO TRAE ESTA FUENTE
-----------------------
No trae temperatura. El archivo de condiciones esta en otro recurso del
repositorio que no se pudo descargar, asi que `temperatura_C` queda vacia.
Medido, sacar la temperatura del conjunto de NMC cuesta 0,09 puntos de RMSE,
de 1,892 a 1,986, dentro de la desviacion de 0,67, asi que la fuente entra con
cinco variables en vez de seis y eso se declara.

Salida, un CSV por celda en proyecto/salida_pouch/ciclos_isu/

Uso  python3 proyecto/features_isu.py          # todas
     python3 proyecto/features_isu.py 5        # solo las primeras cinco
"""
import json, os, sys, time, zipfile, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
ZIP = f"{RAIZ}/descargas/10_ISU_ILCC_pouch/raw_rpt/RPT_json.zip"
SALIDA = f"{RAIZ}/proyecto/salida_pouch/ciclos_isu"
os.makedirs(SALIDA, exist_ok=True)

FUENTE = "ISU-ILCC"
QUIMICA = "NMC"
NOMINAL_AH = 0.25            # placa, celda pouch 502030 de 250 mAh

_nb = json.load(open(f"{RAIZ}/ETL_CP_FelipeRojo.ipynb", encoding="utf-8"))
_src = lambda i: "".join(_nb["cells"][i]["source"])
G = {"display": lambda x: None}
for _marca in ("TOL_CV_V = ", "def features_ciclo", "def soh_celda"):
    _i = next((k for k, c in enumerate(_nb["cells"])
               if c["cell_type"] == "code" and _marca in "".join(c["source"])), None)
    if _i is None:
        raise RuntimeError(f"no se encontro '{_marca}' en el notebook de la ETL")
    exec(_src(_i), G)
features_ciclo = G["features_ciclo"]
soh_celda = G["soh_celda"]
TOL_CV_V, SALTO_MAX_S = G["TOL_CV_V"], G["SALTO_MAX_S"]


def _segundos(marcas):
    t = pd.to_datetime(pd.Series(marcas), errors="coerce")
    return (t - t.iloc[0]).dt.total_seconds().to_numpy()


def _serie(bloque, i):
    """Un trozo de serie temporal. La corriente YA viene con signo, positiva en
    carga y negativa en descarga, verificado, asi que no se le cambia."""
    V = np.asarray(bloque["V"][i], dtype=float)
    I = np.asarray(bloque["I"][i], dtype=float)
    t = _segundos(bloque["t"][i])
    ok = np.isfinite(V) & np.isfinite(I) & np.isfinite(t)
    t, V, I = t[ok], V[ok], I[ok]
    o = np.argsort(t, kind="stable")
    t, V, I = t[o], V[o], I[o]
    nuevo = np.concatenate([[True], np.diff(t) > 0])   # fuera tiempos repetidos
    return t[nuevo], V[nuevo], I[nuevo]


def chequeos(d):
    """Entrega (indice, muestras) con carga y descarga pegadas en un solo ciclo."""
    car, des = d.get("QV_charge_C_5"), d.get("QV_discharge_C_5")
    if not car or not des:
        return
    n = min(len(car["V"]), len(des["V"]))
    # Algunos chequeos traen varios ensayos pegados, con cien veces mas muestras
    # que el resto de la misma celda. Se descartan comparando contra la mediana.
    largos = [len(car["V"][i]) + len(des["V"][i]) for i in range(n)]
    tope = 3 * float(np.median(largos)) if largos else np.inf
    for i in range(n):
        if largos[i] > tope:
            continue
        tc, Vc, Ic = _serie(car, i)
        td, Vd, Id = _serie(des, i)
        if len(tc) < 30 or len(td) < 30:
            continue
        td = td + tc[-1] + 5.0                       # la descarga va despues de la carga
        x = pd.DataFrame({"t_s": np.concatenate([tc, td]),
                          "V": np.concatenate([Vc, Vd]),
                          "I_A": np.concatenate([Ic, Id])})
        x["T_C"] = np.nan                            # esta fuente no entrega temperatura
        yield i, x


def c_rate_carga(x):
    t, V, I = x["t_s"].to_numpy(), x["V"].to_numpy(float), x["I_A"].to_numpy(float)
    car = I > 0
    if car.sum() < 10:
        return {}
    Vc, Ic, tc = V[car], I[car], t[car]
    cv = Vc >= Vc.max() - TOL_CV_V
    cc = ~cv
    if cc.sum() < 4:
        return {}
    icc = float(np.median(Ic[cc]))
    if icc <= 0:
        return {}
    r = {"c_rate_carga": icc / NOMINAL_AH}
    if cv.sum() > 1:
        dt = np.diff(tc[cv]); im = 0.5 * (Ic[cv][1:] + Ic[cv][:-1]); ok = dt <= SALTO_MAX_S
        r["q_cv_frac"] = float((im * dt)[ok].sum()) / 3600.0 / NOMINAL_AH
    return r


def procesar(zf, nombre):
    cel = os.path.basename(nombre).replace(".json", "")
    crudo = zf.read(nombre)
    d = json.loads(crudo)
    while isinstance(d, str):
        d = json.loads(d)
    filas = []
    for i, x in chequeos(d):
        f = features_ciclo(x, QUIMICA)
        if "aux_cap_descarga_Ah" not in f:
            continue
        f.update(c_rate_carga(x))
        f["ciclo"] = i
        filas.append(f)
    if not filas:
        return None
    df = pd.DataFrame(filas)
    df.insert(0, "celda", cel); df.insert(0, "fuente", FUENTE); df.insert(0, "quimica", QUIMICA)
    df["formato"] = "pouch laboratorio"
    df["temperatura_consigna_C"] = np.nan
    df["dod"] = 1.0
    df = soh_celda(df, NOMINAL_AH)
    df.to_csv(f"{SALIDA}/{FUENTE}__{cel}.csv", index=False)
    return df


def main(limite=None):
    t0 = time.time()
    zf = zipfile.ZipFile(ZIP)
    nombres = sorted(n for n in zf.namelist() if n.endswith(".json"))
    if limite:
        nombres = nombres[:limite]
    print(f"=== ISU-ILCC, {len(nombres)} celdas ===", flush=True)
    ok = fallo = 0
    resumen = []
    for k, n in enumerate(nombres, 1):
        try:
            df = procesar(zf, n)
            if df is None:
                fallo += 1; continue
            ok += 1
            v = df[df["soh_pct"].notna()]
            dentro = int(df["en_ventana"].fillna(False).sum())
            resumen.append(dict(celda=df.celda.iloc[0], chequeos=len(df),
                                soh_max=float(v.soh_pct.max()) if len(v) else np.nan,
                                soh_min=float(v.soh_pct.min()) if len(v) else np.nan,
                                en_ventana=dentro))
            if k % 25 == 0 or k == len(nombres):
                print(f"  {k}/{len(nombres)}   {time.time()-t0:.0f} s", flush=True)
        except Exception as e:
            fallo += 1
            print(f"  ERROR {os.path.basename(n)}: {type(e).__name__} {e}", flush=True)
    r = pd.DataFrame(resumen)
    r.to_csv(f"{SALIDA}/_resumen_celdas.csv", index=False)
    print(f"\nceldas procesadas {ok}, con problema {fallo}")
    if len(r):
        print(f"chequeos totales {int(r.chequeos.sum())}   dentro de la ventana "
              f"{int(r.en_ventana.sum())}")
        print(f"celdas que bajan de 70% de SoH  {int((r.soh_min < 70).sum())} de {len(r)}")
        print(f"SoH minimo global {r.soh_min.min():.1f} %")
    print(f"terminado en {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
