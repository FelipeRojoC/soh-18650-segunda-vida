# -*- coding: utf-8 -*-
"""Lectores y limpieza de las tres fuentes de formato pouch.

Las tres entregan el MISMO esquema por ciclo, con las variables ya
adimensionales, porque la prueba del 25-11 mostro que en valores absolutos
el error al pasar de un laboratorio a otro es 14 veces mayor.

Esquema de salida, una fila por celda y ciclo:
    fuente, quimica, formato, celda, nominal_Ah, ciclo, efc, soh_pct,
    v_fin_carga_norm, v_fin_descarga_norm, polarizacion_norm,
    capacidad_carga_rel, energia_carga_rel, energia_descarga_rel,
    eficiencia_coulombica_pct, temperatura_media_C, delta_temperatura_C,
    c_rate_carga, c_rate_descarga, dod_pct, modo_degradacion

Las columnas que una fuente no puede entregar quedan en NaN. XGBoost las
maneja de forma nativa y Random Forest necesita imputar.
"""
import glob, os, re
import numpy as np
import pandas as pd

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS/descargas"
COLS = ["fuente","quimica","formato","celda","nominal_Ah","ciclo","efc","soh_pct",
        "v_fin_carga_norm","v_fin_descarga_norm","polarizacion_norm",
        "capacidad_carga_rel","energia_carga_rel","energia_descarga_rel",
        "eficiencia_coulombica_pct","temperatura_media_C","delta_temperatura_C",
        "c_rate_carga","c_rate_descarga","dod_pct","modo_degradacion"]

# ventanas de tension por quimica, para normalizar los voltajes
VENTANA = {"NMC": (2.5, 4.2), "NMC532": (2.5, 4.1), "NMC811": (2.5, 4.1), "LFP": (2.0, 3.65)}

def _marco(n):
    return pd.DataFrame({c: pd.Series([np.nan]*n, dtype="object" if c in
            ("fuente","quimica","formato","celda","modo_degradacion") else "float64") for c in COLS})

def limpiar_soh(q, nominal, resolucion="ciclo", minimo=5):
    """Capacidad de descarga a SoH limpio. Mismos criterios que el resto del proyecto,
    descarta fuera de 20 a 110 % y suaviza con mediana movil.

    OJO con la ventana de suavizado. Los 15 ciclos que usa el resto del proyecto
    estan calibrados para datos POR CICLO. Cuando las filas son chequeos
    periodicos, cada fila representa decenas de ciclos, de modo que una ventana
    de 15 borra el minimo real. Para esos casos la ventana baja a 3.
    """
    s = 100.0 * pd.Series(q).astype(float) / float(nominal)
    s = s[(s >= 20) & (s <= 110)]
    if len(s) < minimo: return None
    base = 15 if resolucion == "ciclo" else 3
    v = base if len(s) >= base else max(3, (len(s) // 2) * 2 + 1)
    return s.rolling(v, center=True, min_periods=2).median().dropna()


# ============================================================ 09 INL
def leer_inl():
    """Idaho National Laboratory, 44 celdas pouch monocapa NMC532 y NMC811.

    Entrega por ciclo capacidad, eficiencia coulombica, voltaje de fin de carga
    y de fin de descarga. Su valor unico es el MODO DE DEGRADACION etiquetado
    por los autores para cada celda.

    OJO, estas celdas no tienen capacidad nominal declarada porque son
    monocapa de laboratorio, asi que el SoH se calcula contra la mediana de
    los primeros ciclos de cada celda. Hay que declararlo al reportar.
    """
    import openpyxl, warnings; warnings.filterwarnings("ignore")
    base = f"{RAIZ}/09_INL_pouch"
    # metadatos por celda desde el resumen
    wb = openpyxl.load_workbook(f"{base}/raw/Pouch cell_summary.xlsx", data_only=True)
    meta = {}
    for hoja in wb.sheetnames:
        ws = wb[hoja]
        enc = str(ws.cell(row=1, column=2).value or "")
        quim = "NMC811" if "811" in enc else "NMC532"
        for r in ws.iter_rows(min_row=3, values_only=True):
            if r[1] is None: continue
            try: num = int(r[1])
            except Exception: continue
            crate = str(r[2] or "").replace("C", "").strip()
            meta[(hoja, num)] = dict(quimica=quim, crate=float(crate) if crate else np.nan,
                                     eol=r[4], vmax=float(r[5]) if r[5] else 4.1,
                                     modo=(str(r[6]).strip() if r[6] else None))
    for carpeta in sorted(glob.glob(f"{base}/csv/Battery raw data/*/")):
        lote = os.path.basename(carpeta.rstrip("/")).split("_")[0]
        for fcap in sorted(glob.glob(os.path.join(carpeta, "Capacity_Cell*.csv"))):
            cel = re.search(r"Cell(\d+)", os.path.basename(fcap)).group(1)
            num = int(cel)
            m = meta.get((lote, num), {})
            quim = m.get("quimica", "NMC532")
            vmin, vmax = VENTANA.get(quim, (2.5, 4.1))
            try:
                # los cinco lotes nombran las columnas distinto. P462 usa
                # CycleReorder y Amphr, los otros usan Cycle y el numero de celda
                def leer_par(ruta):
                    d = pd.read_csv(ruta)
                    cc = next((c for c in d.columns if c in ("CycleReorder", "Cycle")), None)
                    if cc is None: return None
                    vc = [c for c in d.columns if c != cc and not c.startswith("Unnamed")][-1]
                    return pd.to_numeric(d[vc], errors="coerce").groupby(
                           pd.to_numeric(d[cc], errors="coerce")).last()
                piezas = {"ah_d": leer_par(fcap)}
                if piezas["ah_d"] is None: raise ValueError("no se hallo la columna de ciclo")
                for suf, nom in [("CE", "ce"), ("EOC", "v_c"), ("EOD", "v_d")]:
                    fx = os.path.join(carpeta, f"{suf}_Cell{cel}.csv")
                    if not os.path.exists(fx): continue
                    v = leer_par(fx)
                    if v is not None: piezas[nom] = v
                g = pd.DataFrame(piezas).dropna(subset=["ah_d"])
                g = g[g["ah_d"] > 0]
            except Exception as e:
                print(f"  [INL] {lote} celda {cel}: {e}"); continue
            ref = g["ah_d"].iloc[:5].median()
            s = limpiar_soh(g["ah_d"], ref)
            if s is None: continue
            g = g.loc[g.index.intersection(s.index)]
            o = _marco(len(g))
            o["fuente"] = "INL"; o["quimica"] = quim; o["formato"] = "pouch monocapa"
            o["celda"] = f"{lote}_C{cel}"; o["nominal_Ah"] = ref
            o["ciclo"] = g.index.values
            o["soh_pct"] = s.loc[g.index].values
            o["efc"] = (g["ah_d"].cumsum() / ref).values
            if "v_c" in g: o["v_fin_carga_norm"] = ((g["v_c"] - vmin) / (vmax - vmin)).values
            if "v_d" in g: o["v_fin_descarga_norm"] = ((g["v_d"] - vmin) / (vmax - vmin)).values
            if "v_c" in g and "v_d" in g:
                o["polarizacion_norm"] = ((g["v_c"] - g["v_d"]) / (vmax - vmin)).values
            if "ce" in g: o["eficiencia_coulombica_pct"] = g["ce"].values
            o["c_rate_carga"] = m.get("crate", np.nan)
            o["modo_degradacion"] = m.get("modo")
            yield o


# ====================================================== 10 ISU-ILCC
def leer_isu():
    """ISU-ILCC, 251 celdas pouch NMC de 250 mAh en 63 condiciones.

    Aqui se lee el archivo de desvanecimiento de capacidad, que trae tiempo y
    capacidad por punto de chequeo. Es la fuente que llena el hueco de NMC
    degradado, con 171 celdas bajo 70 % y 117 bajo 60 %.

    Para las demas variables haria falta `Q_interpolated.zip`, de 47,8 MB, o
    `Cycling_json.zip`, de 10,2 GB. No estan descargados.
    """
    NOM = 0.25
    vmin, vmax = VENTANA["NMC"]
    for f in sorted(glob.glob(f"{RAIZ}/10_ISU_ILCC_pouch/csv/capacity_fade/**/*.csv", recursive=True)):
        cel = os.path.basename(f)[:-4]
        rel = "R2" if "Release 2" in f else "R1"
        try:
            d = pd.read_csv(f)
            q = pd.to_numeric(d["Capacity"], errors="coerce")
            t = pd.to_numeric(d["Time"], errors="coerce")
        except Exception as e:
            print(f"  [ISU] {cel}: {e}"); continue
        s = limpiar_soh(q, NOM, resolucion="chequeo")
        if s is None: continue
        idx = s.index
        o = _marco(len(idx))
        o["fuente"] = "ISU-ILCC"; o["quimica"] = "NMC"; o["formato"] = "pouch 502030"
        o["celda"] = f"{rel}_{cel}"; o["nominal_Ah"] = NOM
        o["ciclo"] = np.arange(1, len(idx) + 1)       # son chequeos, no ciclos
        o["soh_pct"] = s.values
        o["efc"] = (q.loc[idx].cumsum() / NOM).values
        yield o


# ======================================================== 11 LG E71A
# columnas del CSV crudo de LG y el nombre corto con que se usan aca
_LG_COLS = {"Time (h)": "t_h", "Cycle Number": "ciclo", "Current (A)": "I_A",
            "Voltage (V)": "V", "Temperature (ºC)": "T_C"}
_LG_TIPOS = {"Time (h)": "float64", "Cycle Number": "float64",
             "Current (A)": "float32", "Voltage (V)": "float32",
             "Temperature (ºC)": "float32"}


def _resumir_lg(ruta, salto_max_s=60, filas_por_trozo=2_000_000):
    """Resume un archivo de LG a una fila por ciclo, leyendolo por trozos.

    OJO IMPORTANTE, por que es por trozos y vectorizado. Los cinco archivos
    suman unos 64 millones de filas y el mas grande pesa 3 GB. Leerlo entero
    pide varios GB de memoria y recorrerlo con un bucle de Python no termina
    nunca. Aca se lee en trozos de 2 millones de filas y dentro de cada trozo
    la integracion se hace por pares de muestras consecutivas sobre todo el
    arreglo de una vez. La memoria queda plana, no depende del tamano del
    archivo. Si se vuelve a escribir con un bucle por ciclo, no termina.

    Se apoya en que los archivos vienen ordenados por tiempo y por ciclo, lo
    que esta verificado, asi que un ciclo no se parte en trozos no vecinos.
    Para no perder el par que cae justo en el corte, la ultima fila de cada
    trozo se arrastra al siguiente marcada con `_cola`, y esa fila se excluye
    de los promedios para no contarla dos veces.

    Un par de muestras consecutivas solo aporta a la integral si los dos
    puntos estan en el mismo ciclo, el salto de tiempo entre ellos no pasa de
    `salto_max_s` y los dos tienen el mismo signo de corriente. Con eso no se
    inventa capacidad al cruzar un reposo ni al pasar de carga a descarga,
    que es el mismo criterio con que se corrigio la capacidad inflada de
    MIT-Stanford.
    """
    integ, agreg = [], []
    cola = None
    lector = pd.read_csv(ruta, usecols=list(_LG_COLS), dtype=_LG_TIPOS,
                         chunksize=filas_por_trozo)
    for ch in lector:
        ch = ch.rename(columns=_LG_COLS).dropna(subset=["t_h", "ciclo", "I_A", "V"])
        if ch.empty:
            continue
        ch["_cola"] = False
        if cola is not None:
            ch = pd.concat([cola, ch], ignore_index=True)
        cola = ch.iloc[[-1]].copy()
        cola["_cola"] = True

        t = ch["t_h"].to_numpy() * 3600.0
        c = ch["ciclo"].to_numpy().astype("int64")
        I = ch["I_A"].to_numpy().astype("float64")
        V = ch["V"].to_numpy().astype("float64")

        # --- integracion por pares consecutivos (regla del trapecio) ---
        dt = np.diff(t)
        ok = (c[1:] == c[:-1]) & (dt > 0) & (dt <= salto_max_s)
        desc = ok & (I[1:] < 0) & (I[:-1] < 0)
        carg = ok & (I[1:] > 0) & (I[:-1] > 0)
        dq = 0.5 * (I[1:] + I[:-1]) * dt / 3600.0                    # Ah
        de = 0.5 * (V[1:] * I[1:] + V[:-1] * I[:-1]) * dt / 3600.0   # Wh
        integ.append(pd.DataFrame({
            "qd": np.where(desc, -dq, 0.0), "ed": np.where(desc, -de, 0.0),
            "qc": np.where(carg,  dq, 0.0), "ec": np.where(carg,  de, 0.0),
        }).groupby(c[1:]).sum())
        del t, c, I, V, dt, ok, desc, carg, dq, de

        # --- agregados por ciclo, sin la fila arrastrada ---
        b = ch[~ch["_cola"]]
        g, p, n = b.groupby("ciclo"), b[b.I_A > 0].groupby("ciclo"), b[b.I_A < 0].groupby("ciclo")
        agreg.append(pd.DataFrame({
            "v_c": p["V"].max(), "v_d": n["V"].min(),
            "t_suma": g["T_C"].sum(), "t_n": g["T_C"].count(),
            "t_max": g["T_C"].max(), "t_ini": g["T_C"].first(),
            "ic_suma": p["I_A"].sum(), "ic_n": p["I_A"].count(),
            "id_suma": n["I_A"].sum(), "id_n": n["I_A"].count(),
        }))
        del ch, b, g, p, n

    if not integ:
        return None
    r = pd.concat(integ).groupby(level=0).sum()
    a = pd.concat(agreg)
    a = pd.DataFrame({
        "v_c": a.groupby(level=0)["v_c"].max(),
        "v_d": a.groupby(level=0)["v_d"].min(),
        "t_med": a.groupby(level=0)["t_suma"].sum() / a.groupby(level=0)["t_n"].sum(),
        "t_max": a.groupby(level=0)["t_max"].max(),
        "t_ini": a.groupby(level=0)["t_ini"].first(),
        "ic": a.groupby(level=0)["ic_suma"].sum() / a.groupby(level=0)["ic_n"].sum(),
        "idd": (a.groupby(level=0)["id_suma"].sum() / a.groupby(level=0)["id_n"].sum()).abs(),
    })
    return r.join(a, how="left")


def leer_lg(salto_max_s=60):
    """LG Chem E71A, 5 celdas pouch automotrices de 69,5 Ah.

    Serie temporal completa con temperatura MEDIDA, asi que entrega las 12
    variables sin estimar ninguna. El tiempo viene en horas y la tension en
    voltios. El resumen por ciclo lo hace `_resumir_lg`, que lee por trozos.
    """
    NOM = 69.5
    vmin, vmax = VENTANA["NMC"]
    for f in sorted(glob.glob(f"{RAIZ}/11_LG_E71A_pouch/raw/*_reduced.csv")):
        cel = os.path.basename(f).replace("_reduced.csv", "")
        try:
            r = _resumir_lg(f, salto_max_s=salto_max_s)
        except Exception as e:
            print(f"  [LG] {cel}: {e}"); continue
        if r is None:
            print(f"  [LG] {cel}: sin filas utiles"); continue
        r = r[r["qd"] > 0]
        if len(r) < 5:
            print(f"  [LG] {cel}: sin ciclos con descarga medible"); continue
        s = limpiar_soh(r["qd"], NOM)
        if s is None:
            print(f"  [LG] {cel}: SoH fuera del rango valido"); continue
        idx = r.index.intersection(s.index)
        r = r.loc[idx]

        wh_nom = NOM * 3.7
        o = _marco(len(r))
        o["fuente"] = "LG-E71A"; o["quimica"] = "NMC"; o["formato"] = "pouch automotriz"
        o["celda"] = cel; o["nominal_Ah"] = NOM
        o["ciclo"]   = r.index.values
        o["soh_pct"] = s.loc[idx].values
        o["efc"]     = (r["qd"].cumsum() / NOM).values
        o["v_fin_carga_norm"]    = ((r["v_c"] - vmin) / (vmax - vmin)).values
        o["v_fin_descarga_norm"] = ((r["v_d"] - vmin) / (vmax - vmin)).values
        o["polarizacion_norm"]   = ((r["v_c"] - r["v_d"]) / (vmax - vmin)).values
        o["capacidad_carga_rel"]  = (r["qc"] / NOM).values
        o["energia_carga_rel"]    = (r["ec"] / wh_nom).values
        o["energia_descarga_rel"] = (r["ed"] / wh_nom).values
        o["eficiencia_coulombica_pct"] = (100 * r["qd"] / r["qc"].replace(0, np.nan)).values
        o["temperatura_media_C"] = r["t_med"].values
        o["delta_temperatura_C"] = (r["t_max"] - r["t_ini"]).values
        o["c_rate_carga"]    = (r["ic"] / NOM).values
        o["c_rate_descarga"] = (r["idd"] / NOM).values
        o["dod_pct"]         = (100 * r["qd"] / NOM).values
        yield o


LECTORES_POUCH = {"INL": leer_inl, "ISU-ILCC": leer_isu, "LG-E71A": leer_lg}
