# -*- coding: utf-8 -*-
"""Un lector por fuente. Todos devuelven el MISMO esquema.

Esquema de salida (una fila por muestra):
    fuente · quimica · celda · ciclo · t_s · V · I_A · T_C

Unidades siempre en sistema internacional: segundos, voltios, amperios, grados C.
T_C queda en NaN cuando la fuente no mide temperatura.

Cada lector es un generador: entrega una celda a la vez, para no cargar
19 GB en memoria.
"""
import glob, os, re, pickle
import numpy as np
import pandas as pd
from . import config as cfg

def _marco(fuente, celda, ciclo, t_s, V, I_A, T_C=None):
    q = cfg.FUENTES[fuente]["quimica"]
    n = len(t_s)
    return pd.DataFrame({
        "fuente": fuente, "quimica": q, "celda": celda, "ciclo": ciclo,
        "t_s": np.asarray(t_s, dtype=float),
        "V": np.asarray(V, dtype=float),
        "I_A": np.asarray(I_A, dtype=float),
        "T_C": (np.asarray(T_C, dtype=float) if T_C is not None else np.full(n, np.nan)),
    })


# --------------------------------------------------------------- HUST
def leer_hust():
    """HUST se publica en .pkl. Cada archivo es una celda:
         d[celda]['data'][ciclo] -> DataFrame con la serie del ciclo
       Unidades originales: corriente en mA, capacidad en mAh, tiempo en s.
    """
    base = cfg.DESCARGAS / "03_HUST" / "csv" / "our_data"
    for ruta in sorted(base.glob("*.pkl")):
        celda = ruta.stem
        try:
            with open(ruta, "rb") as f:
                d = pickle.load(f)[celda]
        except Exception as e:
            print(f"  [HUST] {celda}: no se pudo leer ({e})"); continue
        trozos = []
        for ciclo in sorted(d["data"].keys()):
            df = d["data"][ciclo]
            trozos.append(_marco("HUST", celda, int(ciclo),
                                 df["Time (s)"].to_numpy(),
                                 df["Voltage (V)"].to_numpy(),
                                 df["Current (mA)"].to_numpy() / 1000.0))
        if trozos:
            yield pd.concat(trozos, ignore_index=True)


# --------------------------------------------------------------- XJTU
def leer_xjtu():
    """XJTU se publica en .mat (MATLAB 5.0). Cada archivo es una celda:
         m['data'][0, ciclo] -> struct con la serie del ciclo
       OJO: relative_time_min esta en MINUTOS y se reinicia en cada ciclo.
       Es la unica fuente NMC con temperatura MEDIDA.
    """
    import scipy.io as sio
    base = cfg.DESCARGAS / "04_XJTU" / "csv" / "Battery Dataset"
    for ruta in sorted(base.glob("Batch-*/*.mat")):
        lote = ruta.parent.name
        celda = f"{lote}__{ruta.stem}"
        try:
            m = sio.loadmat(str(ruta), struct_as_record=False, squeeze_me=False)
        except Exception as e:
            print(f"  [XJTU] {celda}: no se pudo leer ({e})"); continue
        if "data" not in m:          # Temperature_Compensation_Data.mat no es una celda
            continue
        data = m["data"]
        trozos = []
        for c in range(data.shape[1]):
            e = data[0, c]
            if not hasattr(e, "voltage_V"): continue
            t = e.relative_time_min.ravel() * 60.0          # minutos -> segundos
            trozos.append(_marco("XJTU", celda, c + 1, t,
                                 e.voltage_V.ravel(),
                                 e.current_A.ravel(),
                                 e.temperature_C.ravel() if hasattr(e, "temperature_C") else None))
        if trozos:
            yield pd.concat(trozos, ignore_index=True)


# ------------------------------------------------------------- TONGJI
def leer_tongji():
    """Tongji usa nomenclatura BioLogic: Ecell/V es el voltaje y <I>/mA la corriente.
       Unidades originales: corriente en mA, capacidad en mAh.
       La temperatura de consigna va en el nombre: CY25-05 = 25 C, 0,5C.
    """
    base = cfg.DESCARGAS / "05_Tongji_University" / "csv"
    for ruta in sorted(base.glob("*/*.csv")):
        celda = ruta.stem
        try:
            d = pd.read_csv(ruta, usecols=["time/s", "Ecell/V", "<I>/mA", "cycle number"])
        except Exception as e:
            print(f"  [Tongji] {celda}: no se pudo leer ({e})"); continue
        d = d.rename(columns={"time/s": "t_s", "Ecell/V": "V",
                              "<I>/mA": "I_mA", "cycle number": "ciclo"})
        d = d.dropna(subset=["t_s", "V", "I_mA", "ciclo"])
        yield _marco("Tongji", celda, d["ciclo"].astype(int).to_numpy(),
                     d["t_s"].to_numpy(), d["V"].to_numpy(),
                     d["I_mA"].to_numpy() / 1000.0)


# -------------------------------------------------------- AMPERE-LYON
def leer_lyon(solo_envejecimiento=True):
    """Ampere-Lyon: CSV con separador PUNTO Y COMA.

    OJO IMPORTANTE: Cycle_Index y Test_Time se REINICIAN en cada archivo.
    Los nombres llevan el rango real (aging0101to0200), asi que hay que
    desplazar el indice de ciclo con ese rango. Sin esto, los 34 archivos de
    una celda se apilan todos sobre los ciclos 1-100 y la curva de SoH sale basura.

    Cada archivo contiene ciclos completos, asi que se entrega uno por uno
    en vez de concatenar la celda entera (son ~1,7 millones de filas por archivo).
    """
    base = cfg.DESCARGAS / "06_Ampere_Lyon" / "csv"
    for dir_celda in sorted(p for p in base.iterdir() if p.is_dir()):
        celda = dir_celda.name
        archivos = sorted(dir_celda.glob("**/agingdata_*/*.csv"))
        # ordenar por el ciclo inicial que indica el nombre
        def inicio(p):
            m = re.search(r"aging(\d+)to(\d+)", p.name)
            return int(m.group(1)) if m else 10**9
        archivos = [p for p in archivos if "charac" not in p.name]
        archivos.sort(key=inicio)
        t_acum = 0.0
        for ruta in archivos:
            m = re.search(r"aging(\d+)to(\d+)", ruta.name)
            if not m:
                continue
            desplazamiento = int(m.group(1)) - 1      # aging0101to0200 -> suma 100
            try:
                d = pd.read_csv(ruta, sep=";", usecols=["Test_Time", "Cycle_Index", "Current", "Voltage"])
            except Exception:
                continue
            d = d.dropna()
            if d.empty:
                continue
            ciclos = d["Cycle_Index"].astype(int).to_numpy() + desplazamiento
            t = d["Test_Time"].to_numpy() + t_acum
            t_acum = float(t.max())
            yield _marco("Ampere-Lyon", celda, ciclos, t,
                         d["Voltage"].to_numpy(), d["Current"].to_numpy())


# ------------------------------------------------------- MIT-STANFORD
def leer_mit(limite=None):
    """MIT-Stanford: CSV por celda, ya en unidades SI. Trae temperatura MEDIDA
       y resistencia interna. Archivos de ~136 MB cada uno.
    """
    base = cfg.DESCARGAS / "02_MIT_Stanford_TRI" / "csv"
    rutas = sorted(base.glob("*.csv"))
    if limite: rutas = rutas[:limite]
    for ruta in rutas:
        celda = ruta.stem
        try:
            d = pd.read_csv(ruta, usecols=["Test_Time", "Cycle_Index", "Current", "Voltage", "Temperature"])
        except Exception as e:
            print(f"  [MIT] {celda}: no se pudo leer ({e})"); continue
        d = d.dropna(subset=["Test_Time", "Cycle_Index", "Current", "Voltage"])
        yield _marco("MIT-Stanford", celda, d["Cycle_Index"].astype(int).to_numpy(),
                     d["Test_Time"].to_numpy(), d["Voltage"].to_numpy(),
                     d["Current"].to_numpy(), d["Temperature"].to_numpy())


LECTORES = {"HUST": leer_hust, "XJTU": leer_xjtu, "Tongji": leer_tongji,
            "Ampere-Lyon": leer_lyon, "MIT-Stanford": leer_mit}


# ----------------------------------------------------------------- KIT
def leer_kit_resultados():
    """KIT (Luh y Blank, 2024) - datos de RESULTADOS, no serie temporal.

    Son medidas por chequeo periodico, no por ciclo: el nivel de agregacion
    que pide el anteproyecto. Un archivo por celda:
        cell_eocv2_P<pool>_<n>_S<slave>_C<cell>.csv

    Lo que aporta y ninguna otra fuente NMC tiene:
      - soh_cap           : el SoH ya calculado por los autores
      - t_avg_degC        : temperatura MEDIDA (media del chequeo)
      - t_start_degC / t_end_degC : para delta de temperatura
      - age_temp          : temperatura de consigna (0 a 40 C)
      - age_soc           : ventana de SOC del envejecimiento
      - age_chg_rate / age_dischg_rate : C-rates de consigna
      - cyc_duration_s    : duracion del ciclo
      - delta_q_chg_Ah / delta_q_dischg_Ah : capacidades
      - delta_e_chg_Wh / delta_e_dischg_Wh : energias

    Devuelve un DataFrame por celda, en el esquema de resultados (no el de
    serie temporal): una fila por chequeo.
    """
    base = cfg.DESCARGAS / "07_KIT" / "csv"
    archivos = sorted(base.glob("**/cell_eocv2_*.csv"))
    if not archivos:
        print(f"  [KIT] no hay archivos en {base}. Ver DESCARGAR_MANUAL.txt")
        return
    for ruta in archivos:
        m = re.search(r"cell_eocv2_P(\d+)_(\d+)_S(\d+)_C(\d+)", ruta.stem)
        celda = f"P{m.group(1)}_{m.group(2)}_S{m.group(3)}_C{m.group(4)}" if m else ruta.stem
        try:
            d = pd.read_csv(ruta, sep=";")
        except Exception as e:
            print(f"  [KIT] {celda}: no se pudo leer ({e})"); continue
        d.insert(0, "celda", celda)
        d.insert(0, "quimica", "NMC")
        d.insert(0, "fuente", "KIT")
        yield d
