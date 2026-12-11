# -*- coding: utf-8 -*-
"""Arma datasetglobal, la tabla unica con la que se entrena.

QUE SALE DE ACA
---------------
  salida_notebook/datasetglobal.csv
      Una fila por celda y ciclo DENTRO de la ventana 85 a 60 % de SoH, con
      las nueve variables de entrada. Solo las fuentes que traen serie
      temporal por ciclo, porque son las unicas de donde esas nueve se pueden
      calcular. Esta es la que entrena.

  salida_notebook/datasetglobal_curvas.csv
      INL e ISU-ILCC, que solo traen la curva de SoH. NO entrena. Sirve para
      sostener que la forma de la degradacion se repite en formato pouch.

  salida_notebook/datasetglobal_conteo.csv
      Celdas y ciclos por fuente y por tramo. Es una tabla del informe.

POR QUE VAN SEPARADAS. Mezclarlas fue justo el error del 25-11. Una fuente
sin las nueve variables entra al modelo como filas vacias y arrastra la
imputacion, asi que se queda afuera y se dice por que.

LAS NUEVE VARIABLES DE ENTRADA
  voltaje_medio_descarga_V   voltaje_min_V          pendiente_dvdt_media
  pendiente_dvdt_max         tiempo_fase_cv_s       razon_cv
  q_cv_frac                  temperatura_C          c_rate_carga

QUE NO ENTRA, Y POR QUE
  capacidad y energia de descarga, numero de ciclo, ciclos equivalentes y
  profundidad de descarga, porque se calculan con la capacidad y la capacidad
  es el objetivo. Meterlas es fuga del objetivo.

Para correrlo:
    python3 proyecto/construir_datasetglobal.py
"""
import glob, os, sys, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
SAL = f"{RAIZ}/salida_notebook"

SOH_ALTO, SOH_BAJO, TRAMO = 85.0, 60.0, 5.0
EXCLUIR = r"Batch-5|Batch-6"          # mismo criterio que la ETL
UMBRAL_ATIPICO = 10                   # decision ya tomada, ver C-54 del notebook
TIEMPOS = ["tiempo_fase_cc_s", "tiempo_fase_cv_s", "tiempo_descarga_s"]

NUEVE = ["voltaje_medio_descarga_V", "voltaje_min_V", "pendiente_dvdt_media",
         "pendiente_dvdt_max", "tiempo_fase_cv_s", "razon_cv", "q_cv_frac",
         "temperatura_C", "c_rate_carga"]
LLAVES = ["quimica", "fuente", "formato", "celda", "ciclo", "soh_pct", "tramo"]

FORMATO = {"Tongji": "18650", "XJTU": "18650", "HUST": "18650", "Ampere-Lyon": "18650",
           "MIT-Stanford": "18650", "UConn-ILCC": "18650", "LG-E71A": "pouch automotriz",
           "ISU-ILCC": "pouch 502030", "INL": "pouch monocapa"}
NOMINAL = {"Tongji": 3.5, "XJTU": 2.0, "HUST": 1.1, "Ampere-Lyon": 1.1, "MIT-Stanford": 1.1,
           "UConn-ILCC": 2.25, "LG-E71A": 69.5, "ISU-ILCC": 0.25, "INL": 0.025}


def leer_ciclos():
    partes = [pd.read_csv(f) for f in sorted(glob.glob(f"{SAL}/ciclos/*.csv"))]
    lg = sorted(glob.glob(f"{RAIZ}/proyecto/salida_pouch/ciclos_lg/LG-E71A__*.csv"))
    partes += [pd.read_csv(f) for f in lg]
    d = pd.concat(partes, ignore_index=True)
    return d[~d["celda"].astype(str).str.contains(EXCLUIR, regex=True, na=False)].copy()


def main():
    print("1. leyendo los CSV por celda...")
    d = leer_ciclos()
    print(f"   {d['celda'].nunique()} celdas, {len(d)} ciclos, fuentes {sorted(d['fuente'].unique())}")

    print("2. pegando las variables adimensionales...")
    ad_r = f"{SAL}/variables_adimensionales.csv"
    if os.path.exists(ad_r):
        ad = pd.read_csv(ad_r).drop_duplicates(["fuente", "celda", "ciclo"])
        ad.loc[ad["fuente"] == "UConn-ILCC", "q_cv_frac"] = np.nan   # no tiene fase CV registrada
        trae = [c for c in ["c_rate_carga", "q_cv_frac", "dvdq_norm"] if c in ad.columns]
        # LG ya las trae calculadas, no se pisan
        d = d.merge(ad[["fuente", "celda", "ciclo"] + trae], on=["fuente", "celda", "ciclo"],
                    how="left", suffixes=("", "_ad"))
        for c in trae:
            if f"{c}_ad" in d.columns:
                d[c] = d[c].fillna(d[f"{c}_ad"])
                d = d.drop(columns=[f"{c}_ad"])
    else:
        print("   AVISO, falta variables_adimensionales.csv, saldra sin q_cv_frac")

    print("3. temperatura, medida si existe y si no la de consigna...")
    if "temperatura_media_C" not in d.columns:
        d["temperatura_media_C"] = np.nan
    if "temperatura_consigna_C" not in d.columns:
        d["temperatura_consigna_C"] = np.nan
    d["temperatura_C"] = d["temperatura_media_C"].fillna(d["temperatura_consigna_C"])
    d["temperatura_tipo"] = np.where(d["temperatura_media_C"].notna(), "medida", "consigna")

    print(f"4. quitando ciclos atipicos, tiempo mayor a {UMBRAL_ATIPICO} veces la mediana de su celda...")
    hay = [c for c in TIEMPOS if c in d.columns]
    razon = d[hay].div(d.groupby(["fuente", "celda"])[hay].transform("median"))
    d["ciclo_atipico"] = (razon > UMBRAL_ATIPICO).any(axis=1)
    print("   por fuente (%)", (d.groupby("fuente")["ciclo_atipico"].mean() * 100).round(2).to_dict())
    d = d[~d["ciclo_atipico"]].copy()

    print("5. recortando a la ventana 85 a 60 % de SoH...")
    d = d[d["soh_pct"].notna() & (d["soh_pct"] >= SOH_BAJO) & (d["soh_pct"] <= SOH_ALTO)].copy()
    bordes = np.arange(SOH_BAJO, SOH_ALTO + TRAMO, TRAMO)
    etiq = [f"{int(bordes[i])}-{int(bordes[i+1])}" for i in range(len(bordes) - 1)]
    d["tramo"] = pd.cut(d["soh_pct"], bins=bordes, labels=etiq, include_lowest=True)
    d["formato"] = d["fuente"].map(FORMATO)
    d["nominal_Ah"] = d["fuente"].map(NOMINAL)

    faltan = [v for v in NUEVE if v not in d.columns]
    if faltan:
        print("   ERROR, faltan columnas:", faltan); sys.exit(1)
    g = d[LLAVES + ["nominal_Ah", "temperatura_tipo"] + NUEVE].copy()
    g.to_csv(f"{SAL}/datasetglobal.csv", index=False)

    print("6. tabla aparte con las fuentes que solo traen curva...")
    cur = []
    for nom, arch in [("INL", "pouch_INL.csv"), ("ISU-ILCC", "pouch_ISU_ILCC.csv")]:
        r = f"{RAIZ}/proyecto/salida_pouch/{arch}"
        if not os.path.exists(r):
            print(f"   [falta] {r}"); continue
        c = pd.read_csv(r)[["fuente", "quimica", "formato", "celda", "nominal_Ah", "ciclo", "soh_pct"]]
        cur.append(c[(c["soh_pct"] >= SOH_BAJO) & (c["soh_pct"] <= SOH_ALTO)])
    if cur:
        cu = pd.concat(cur, ignore_index=True)
        cu.to_csv(f"{SAL}/datasetglobal_curvas.csv", index=False)
    else:
        cu = pd.DataFrame()

    print("\n================ datasetglobal ================")
    print(f"{len(g)} ciclos, {g['celda'].nunique()} celdas, {g['fuente'].nunique()} fuentes\n")
    r = g.groupby(["quimica", "fuente"]).agg(
        celdas=("celda", "nunique"), ciclos=("celda", "size"),
        soh_min=("soh_pct", "min"), soh_max=("soh_pct", "max")).round(1)
    print(r.to_string())
    print("\nciclos por tramo y quimica")
    print(pd.crosstab(g["tramo"], g["quimica"], margins=True, margins_name="total").to_string())
    print("\ncompletitud de las nueve variables por fuente (% de filas con dato)")
    print((100 * g.groupby("fuente")[NUEVE].apply(lambda x: x.notna().mean())).round(0).to_string())

    conteo = g.groupby(["quimica", "fuente", "tramo"], observed=True).agg(
        celdas=("celda", "nunique"), ciclos=("celda", "size")).reset_index()
    conteo.to_csv(f"{SAL}/datasetglobal_conteo.csv", index=False)

    if len(cu):
        print(f"\n--- datasetglobal_curvas (NO entrena) --- {len(cu)} filas, "
              f"{cu['celda'].nunique()} celdas")
        print(cu.groupby("fuente").agg(celdas=("celda", "nunique"), filas=("celda", "size"),
              soh_min=("soh_pct", "min")).round(1).to_string())
    print(f"\nguardado en {SAL}/datasetglobal.csv y datasetglobal_conteo.csv")


if __name__ == "__main__":
    main()
