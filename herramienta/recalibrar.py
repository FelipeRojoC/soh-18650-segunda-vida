# -*- coding: utf-8 -*-
"""
recalibrar.py  ·  Entrena un modelo propio con las celdas del laboratorio
Proyecto Capstone, Felipe Rojo Cortes, UCN

POR QUE HACE FALTA
    El modelo entregado no sirve con celdas de un proveedor que no estuvo en
    el entrenamiento. Esta medido, en seis de ocho casos estima peor que decir
    el promedio. La solucion no es cambiar de modelo, es recalibrarlo con
    celdas propias.

CUANTAS CELDAS
    Medido en seis laboratorios distintos.
        3 celdas   2,3 a 4,8 puntos de error, no alcanza
        8 celdas   2,0 a 3,8 puntos, empieza a servir
       12 celdas   1,6 a 3,2 puntos, ya sirve para decidir destino
       20 celdas   1,4 a 2,9 puntos, equivale al modelo del proyecto
       30 celdas   la mejora se aplana, no vale la pena seguir

CUANTAS MEDICIONES POR CELDA
    Los numeros de arriba valen si cada celda se midio muchas veces mientras se
    degradaba. Con 20 celdas y pocas mediciones repartidas entre 85 y 60%
        2 por celda   2,6 a 7,0 puntos, no alcanza
        5 por celda   1,9 a 3,5 puntos
       10 por celda   1,9 a 3,0 puntos, casi lo mismo que con todas
    Medir cada celda una sola vez NO sirve para recalibrar.

QUE NECESITA, una de estas dos cosas
    --lista    un CSV con una fila por archivo del ciclador y las columnas archivo
               y celda, y en LFP tambien temperatura. Cada archivo es un ciclo completo
               de carga y descarga. El programa calcula las variables y el SoH.
    --carpeta  un CSV por celda, un ciclo por fila, con las variables ya calculadas
               y la columna soh_pct medida en laboratorio.

QUE ENTREGA
    Un modelo que se usa con estimar_soh.py --modelo. Dentro van su margen (percentil
    90 del error) y sus umbrales de decision, medidos en celdas que no entrenaron.

USO
    python3 herramienta/recalibrar.py --lista mis_ciclos.csv --quimica NMC --nominal 2.0
    python3 herramienta/recalibrar.py --carpeta mis_celdas --quimica NMC
    python3 herramienta/recalibrar.py --carpeta mis_celdas --quimica NMC --salida mi_modelo.joblib
"""
import argparse, glob, os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARS = {"NMC": ["voltaje_medio_descarga_V", "pendiente_dvdt_media",
                "pendiente_dvdt_max", "c_rate_carga"],
        "LFP": ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
                "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac",
                "temperatura_C", "c_rate_carga"]}


def desde_ciclador(a, ap):
    """Arma la tabla de entrenamiento leyendo los archivos del ciclador."""
    import estimar_soh as es
    if not a.nominal:
        ap.error("con --lista hace falta --nominal, la capacidad de placa en Ah")
    L = pd.read_csv(a.lista, dtype={"celda": str, "archivo": str})
    faltan = [c for c in ("archivo", "celda") if c not in L.columns]
    if a.quimica == "LFP" and "temperatura" not in L.columns and not a.col_temperatura:
        faltan.append("temperatura")
    if faltan:
        sys.exit(f"ERROR, a la lista le faltan las columnas {faltan}")
    base = os.path.dirname(os.path.abspath(a.lista))
    etl = es.definiciones_etl()
    filas = []
    for _, r in L.iterrows():
        ruta = r.archivo if os.path.isabs(r.archivo) else os.path.join(base, r.archivo)
        T = None if a.col_temperatura else (r["temperatura"] if "temperatura" in L.columns else None)
        x = es.leer(ruta, a.col_tiempo, a.col_voltaje, a.col_corriente, a.col_temperatura, T)
        f = es.variables(x, a.quimica, a.nominal, *etl)
        malas = [v for v in VARS[a.quimica] if not np.isfinite(f.get(v, np.nan))]
        if malas or not f.get("aux_cap_descarga_Ah"):
            print(f"AVISO, se omite {r.archivo}, no se pudo calcular {malas or 'la capacidad'}")
            continue
        filas.append(dict({v: f[v] for v in VARS[a.quimica]}, celda=r.celda,
                          soh_pct=100 * f["aux_cap_descarga_Ah"] / a.nominal))
    if not filas:
        sys.exit("ERROR, ningun archivo de la lista se pudo usar")
    return pd.DataFrame(filas)


def main():
    ap = argparse.ArgumentParser(description="Entrena un modelo con celdas propias")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--lista", help="CSV con las columnas archivo y celda, un ciclo por archivo")
    g.add_argument("--carpeta", help="carpeta con un CSV por celda y las variables calculadas")
    ap.add_argument("--nominal", type=float, help="capacidad nominal en Ah, para --lista")
    ap.add_argument("--col-tiempo", default="t_s"); ap.add_argument("--col-voltaje", default="V")
    ap.add_argument("--col-corriente", default="I_A"); ap.add_argument("--col-temperatura")
    ap.add_argument("--quimica", required=True, choices=["NMC", "LFP"])
    ap.add_argument("--salida", default=None)
    a = ap.parse_args()

    from sklearn.model_selection import GroupKFold
    from sklearn.metrics import mean_squared_error
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    from xgboost import XGBRegressor
    import joblib

    vs = VARS[a.quimica]
    if a.lista:
        d = desde_ciclador(a, ap)
        destino = os.path.dirname(os.path.abspath(a.lista))
    else:
        arch = sorted(glob.glob(os.path.join(a.carpeta, "*.csv")))
        if not arch:
            sys.exit(f"ERROR, no hay CSV en {a.carpeta}")
        partes = []
        for f in arch:
            d = pd.read_csv(f)
            if "celda" not in d.columns:
                d["celda"] = os.path.basename(f).replace(".csv", "")
            partes.append(d)
        d = pd.concat(partes, ignore_index=True)
        destino = a.carpeta
    faltan = [c for c in vs + ["soh_pct"] if c not in d.columns]
    if faltan:
        sys.exit(f"ERROR, faltan columnas {faltan}")
    d = d.dropna(subset=["soh_pct"])
    d = d[(d.soh_pct <= 85) & (d.soh_pct >= 60)]
    n = d.celda.nunique()
    print(f"celdas {n}   ciclos en ventana {len(d)}")
    if n < 5:
        sys.exit("ERROR, hacen falta al menos 5 celdas. Con menos no se puede medir el error.")

    def mk():
        return Pipeline([("i", SimpleImputer(strategy="median")),
                         ("m", XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.06,
                                            subsample=0.9, colsample_bytree=0.9,
                                            random_state=42, n_jobs=-1, verbosity=0))])

    pl = min(5, n)
    e, eb, dif = [], [], []
    for rep in range(3):
        rs = np.random.RandomState(42 + rep)
        mapa = {c: i for i, c in enumerate(rs.permutation(d.celda.unique()))}
        for itr, ite in GroupKFold(n_splits=pl).split(d, groups=d.celda.map(mapa)):
            tr, te = d.iloc[itr], d.iloc[ite]
            m = mk(); m.fit(tr[vs], tr.soh_pct)
            pr = m.predict(te[vs])
            dif.append(pr - te.soh_pct.to_numpy())
            e.append(mean_squared_error(te.soh_pct, pr) ** 0.5)
            eb.append(mean_squared_error(te.soh_pct, np.full(len(te), tr.soh_pct.mean())) ** 0.5)
    e, eb = np.array(e), np.array(eb)
    print(f"\nerror del modelo propio   {e.mean():.2f} puntos, mediana {np.median(e):.2f}, "
          f"rango {e.min():.2f} a {e.max():.2f}")
    print(f"error de decir el promedio {eb.mean():.2f} puntos")
    if e.mean() < eb.mean():
        print(f"el modelo le gana a la linea base por {eb.mean()/e.mean():.1f} veces")
    else:
        print("ATENCION, el modelo NO le gana a decir el promedio. Hacen falta mas celdas,")
        print("o las celdas que hay son demasiado parecidas entre si.")

    # margen y umbrales, medidos en celdas que no entrenaron el modelo de cada vuelta
    dif = np.concatenate(dif)
    margen = float(np.percentile(np.abs(dif), 90))
    alto = 70 + max(0.0, float(np.percentile(dif, 99)))    # solo 1% sobreestima mas que esto
    bajo = 70 - max(0.0, float(np.percentile(-dif, 95)))   # solo 5% subestima mas que esto
    alto, bajo = float(np.ceil(alto * 2) / 2), float(np.floor(bajo * 2) / 2)
    print(f"margen, 9 de cada 10 casos   mas menos {margen:.1f} puntos")
    print(f"umbrales   apta desde {alto:.1f}, reciclaje bajo {bajo:.1f}, entre ambos ensayo completo")
    med = d.groupby("celda").size().median()
    avisos = []
    if e.mean() >= eb.mean():
        avisos.append("este modelo no le gana a decir el promedio, no lo uses para decidir")
    if n < 12:
        avisos.append(f"se hizo con {n} celdas, con 12 a 20 el error mejora bastante")
    if med < 5:
        avisos.append(f"hay {med:.0f} mediciones por celda, se necesitan 5 o mas y ojala 10")
    if d[d.soh_pct < 70].celda.nunique() < 5:
        avisos.append("menos de 5 celdas llegan bajo 70%, los umbrales no estan comprobados ahi")

    final = mk(); final.fit(d[vs], d.soh_pct)
    sal = a.salida or os.path.join(destino, f"modelo_propio_{a.quimica}.joblib")
    joblib.dump({"modelo": final, "variables": vs, "quimica": a.quimica,
                 "celdas": int(n), "ciclos": int(len(d)),
                 "error_validado": float(e.mean()), "margen": margen,
                 "umbrales": (bajo, alto), "avisos": avisos}, sal)
    print(f"\nmodelo guardado en {sal}")
    for t in avisos:
        print(f"AVISO, {t}")
    print(f"\npara usarlo   python3 herramienta/estimar_soh.py --archivo ciclo.csv "
          f"--quimica {a.quimica} --nominal <Ah> --modelo \"{sal}\"")


if __name__ == "__main__":
    main()
