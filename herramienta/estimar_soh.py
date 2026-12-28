# -*- coding: utf-8 -*-
"""
estimar_soh.py  ·  Herramienta de estimacion de estado de salud
Proyecto Capstone, Felipe Rojo Cortes, UCN

QUE HACE
    Lee el archivo que exporta el ciclador despues de UN ciclo de carga y
    descarga, calcula las variables, carga el modelo entrenado y entrega el
    estado de salud estimado, su margen y el destino sugerido.

USO
    python3 herramienta/estimar_soh.py --archivo ciclo.csv --quimica NMC --nominal 2.0
    python3 herramienta/estimar_soh.py --demo                 # corre un ejemplo real
    python3 herramienta/estimar_soh.py --archivo c.csv --quimica LFP --nominal 1.1 \
            --temperatura 25 \
            --col-tiempo "Test_Time" --col-voltaje "Voltage" --col-corriente "Current"

QUE ESPERA EL ARCHIVO
    Una fila por muestra, con al menos tres columnas, tiempo en segundos,
    voltaje en voltios y corriente en amperios, positiva en carga y negativa
    en descarga. El ciclo tiene que incluir la carga y la descarga completas.

    En LFP el modelo usa ademas la temperatura del ensayo, en grados Celsius.
    Se entrega de una de estas dos formas
        --temperatura 25                 la consigna de la camara o la de la sala
        --col-temperatura "Aux_Temp"     la columna, si el ciclador la registro
    En NMC no hace falta, porque ese modelo no la usa.

MODELO PROPIO
    Con --modelo se usa un modelo hecho con recalibrar.py en vez del entregado.
    El margen y los umbrales salen entonces de las celdas del laboratorio.
        python3 herramienta/estimar_soh.py --archivo ciclo.csv --quimica NMC \
                --nominal 2.0 --modelo mis_celdas/modelo_propio_NMC.joblib
    Abre solo modelos hechos por tu laboratorio, un .joblib ajeno puede ejecutar codigo.

LO QUE NO HACE, Y HAY QUE SABERLO
    No certifica la celda. El margen es de 2,3 a 4,2 puntos de salud, asi que
    una celda estimada en 72 puede estar en 68. Sirve para decidir a que celda
    se le hace el ensayo completo, no para reemplazarlo.
    Y no sirve con celdas de un proveedor que no este representado en el
    entrenamiento. Para eso hay que recalibrar, ver recalibrar.py
"""
import argparse, json, os, sys
import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELOS = os.path.join(RAIZ, "modelos")

# temperaturas que aparecen en los ciclos LFP con que se entreno el modelo
TEMP_LFP = (25.0, 50.0)

# margen medido, percentil 90 del error absoluto en celdas 18650 nunca vistas
MARGEN = {"NMC": 2.6, "LFP": 4.2}

# umbrales de decision, (reciclaje bajo, apta desde), medidos en celdas 18650
# nunca vistas. No estan en 70 porque dejan margen para el error del modelo.
#   apta desde       99% de las estimaciones junto al umbral tenia SoH real de 70 o mas
#   reciclaje bajo   95% o mas de las estimaciones junto al umbral tenia SoH real menor que 70
UMBRALES = {"NMC": (64.5, 72.0), "LFP": (65.5, 74.0)}


def definiciones_etl():
    """Toma features_ciclo del notebook de la ETL ejecutando su celda, para que
    la herramienta no se desincronice si la definicion cambia."""
    nb = json.load(open(os.path.join(RAIZ, "notebooks", "ETL_CP_FelipeRojo.ipynb"), encoding="utf-8"))
    G = {"display": lambda x: None}
    for marca in ("TOL_CV_V = ", "def features_ciclo"):
        i = next((k for k, c in enumerate(nb["cells"])
                  if c["cell_type"] == "code" and marca in "".join(c["source"])), None)
        if i is None:
            sys.exit(f"ERROR, no se encontro '{marca}' en el notebook de la ETL")
        exec("".join(nb["cells"][i]["source"]), G)
    return G["features_ciclo"], G["TOL_CV_V"], G["SALTO_MAX_S"]


def leer(ruta, c_t, c_v, c_i, c_temp=None, temperatura=None):
    for sep in (",", ";", "\t"):
        try:
            d = pd.read_csv(ruta, sep=sep)
            if len(d.columns) >= 3:
                break
        except Exception:
            continue
    else:
        sys.exit(f"ERROR, no se pudo leer {ruta}")
    faltan = [c for c in (c_t, c_v, c_i, c_temp) if c is not None and c not in d.columns]
    if faltan:
        sys.exit(f"ERROR, faltan columnas {faltan}.\nEl archivo tiene {list(d.columns)[:12]}")
    x = d[[c_t, c_v, c_i]].copy()
    x.columns = ["t_s", "V", "I_A"]
    # la temperatura va aparte del dropna, un sensor con huecos no debe botar muestras
    if c_temp is not None:
        x["T_C"] = d[c_temp]
    else:
        x["T_C"] = np.nan if temperatura is None else temperatura
    x = x.apply(pd.to_numeric, errors="coerce").dropna(subset=["t_s", "V", "I_A"]).sort_values("t_s")
    x = x[np.concatenate([[True], np.diff(x.t_s.to_numpy()) > 0])]
    return x


def variables(x, quimica, nominal, features_ciclo, TOL_CV_V, SALTO_MAX_S):
    f = features_ciclo(x, quimica)
    # la ETL la llama temperatura_media_C y el modelo la espera como temperatura_C
    f["temperatura_C"] = f.get("temperatura_media_C", np.nan)
    t, V, I = x.t_s.to_numpy(), x.V.to_numpy(float), x.I_A.to_numpy(float)
    car = I > 0
    if car.sum() >= 10:
        Vc, Ic, tc = V[car], I[car], t[car]
        cv = Vc >= Vc.max() - TOL_CV_V
        cc = ~cv
        if cc.sum() >= 4:
            icc = float(np.median(Ic[cc]))
            if icc > 0:
                f["c_rate_carga"] = icc / nominal
                if cv.sum() > 1:
                    dt = np.diff(tc[cv]); im = 0.5 * (Ic[cv][1:] + Ic[cv][:-1])
                    ok = dt <= SALTO_MAX_S
                    f["q_cv_frac"] = float((im * dt)[ok].sum()) / 3600.0 / nominal
    return f


def cargar_modelo(ruta, quimica):
    """Devuelve el paquete del modelo con su margen y sus umbrales."""
    import joblib
    if ruta is None:
        p = joblib.load(os.path.join(MODELOS, f"modelo_final_{quimica}.joblib"))
        return dict(p, margen=MARGEN[quimica], umbrales=UMBRALES[quimica], propio=False)
    if not os.path.isfile(ruta):
        sys.exit(f"ERROR, no existe el modelo {ruta}")
    p = joblib.load(ruta)
    faltan = [k for k in ("modelo", "variables", "quimica", "margen", "umbrales")
              if not isinstance(p, dict) or k not in p]
    if faltan:
        sys.exit(f"ERROR, al modelo le faltan {faltan}. Vuelve a crearlo con recalibrar.py")
    if p["quimica"] != quimica:
        sys.exit(f"ERROR, el modelo es de {p['quimica']} y pediste {quimica}")
    return dict(p, propio=True)


def destino(soh, umbrales):
    bajo, alto = umbrales
    s = round(soh, 1)      # se decide con el mismo valor que se muestra
    if s >= alto:
        return "Apta para segunda vida, operar entre 20% y 80%"
    if s < bajo:
        return "Reciclaje"
    return "Ensayo completo antes de decidir"


def main():
    ap = argparse.ArgumentParser(description="Estima el estado de salud de una celda")
    ap.add_argument("--archivo"); ap.add_argument("--quimica", choices=["NMC", "LFP"])
    ap.add_argument("--nominal", type=float, help="capacidad nominal de placa, en Ah")
    ap.add_argument("--col-tiempo", default="t_s"); ap.add_argument("--col-voltaje", default="V")
    ap.add_argument("--col-corriente", default="I_A")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--temperatura", type=float,
                   help="temperatura del ensayo en grados Celsius, obligatoria en LFP si no hay columna")
    g.add_argument("--col-temperatura", help="columna con la temperatura medida, en grados Celsius")
    ap.add_argument("--modelo", help="modelo propio creado con recalibrar.py")
    ap.add_argument("--demo", action="store_true", help="corre un ejemplo con datos reales")
    a = ap.parse_args()

    if a.demo:
        return demo()
    if not (a.archivo and a.quimica and a.nominal):
        ap.error("hacen falta --archivo, --quimica y --nominal, o bien --demo")

    p = cargar_modelo(a.modelo, a.quimica)
    if "temperatura_C" in p["variables"] and a.temperatura is None and not a.col_temperatura:
        ap.error("en LFP el modelo usa la temperatura del ensayo. Agrega --temperatura 25 "
                 "con la que corresponda, o --col-temperatura con el nombre de la columna")

    features_ciclo, TOL, SALTO = definiciones_etl()
    x = leer(a.archivo, a.col_tiempo, a.col_voltaje, a.col_corriente,
             a.col_temperatura, a.temperatura)
    print(f"leidas {len(x)} muestras, de {x.t_s.min():.0f} a {x.t_s.max():.0f} s")
    f = variables(x, a.quimica, a.nominal, features_ciclo, TOL, SALTO)

    vs = p["variables"]
    faltan = [v for v in vs if v not in f or not np.isfinite(f.get(v, np.nan))]
    if faltan:
        print(f"\nERROR, no se pudieron calcular estas variables  {faltan}")
        if "temperatura_C" in faltan:
            print("La columna de temperatura no tiene valores numericos. Usa --temperatura.")
        if faltan != ["temperatura_C"]:
            print("Revisa que el ciclo incluya la carga y la descarga completas.")
        sys.exit(1)
    fila = pd.DataFrame([{v: f[v] for v in vs}])
    soh = float(p["modelo"].predict(fila)[0])
    informe(p, a.quimica, vs, fila, soh)


def informe(p, quimica, vs, fila, soh):
    m, umbrales = p["margen"], p["umbrales"]
    print("\n" + "=" * 62)
    print(f"  ESTADO DE SALUD ESTIMADO     {soh:5.1f} %")
    print(f"  Margen, 9 de cada 10 casos   entre {soh-m:.1f} y {soh+m:.1f} %")
    print(f"  Destino sugerido             {destino(soh, umbrales)}")
    print(f"  Regla en {quimica}                 apta desde {umbrales[1]:.1f}, reciclaje bajo {umbrales[0]:.1f}")
    print("=" * 62)
    if p["propio"]:
        print(f"\n  modelo propio, hecho con {p.get('celdas', '?')} celdas y {p.get('ciclos', '?')} mediciones")
    print("\n  variables calculadas")
    for v in vs:
        print(f"    {v:28} {fila[v].iloc[0]:12.5g}")
    print("\n  AVISOS")
    print("    Esta estimacion NO certifica la celda. Para certificar hace falta")
    print("    el ensayo completo de capacidad.")
    if p["propio"]:
        print("    Vale solo para celdas del mismo tipo y ensayadas igual que las que")
        print("    se usaron para recalibrar.")
        for aviso in p.get("avisos", []):
            print(f"    OJO, {aviso}")
    else:
        print("    Vale solo si la celda viene de un proveedor representado en el")
        print("    entrenamiento. Si no, recalibra con celdas propias.")
    if "temperatura_C" in vs and not p["propio"]:
        T = float(fila["temperatura_C"].iloc[0])
        if not TEMP_LFP[0] <= T <= TEMP_LFP[1]:
            print(f"    OJO, {T:.1f} grados queda fuera de los {TEMP_LFP[0]:.0f} a {TEMP_LFP[1]:.0f} grados Celsius con que")
            print("    se entreno el modelo. Revisa la unidad, o toma la estimacion con cautela.")
    if soh > 85 or soh < 60:
        print("    OJO, la estimacion cae fuera de la ventana 85 a 60 % en que se")
        print("    entreno el modelo, asi que es menos confiable.")


def demo():
    print("MODO DEMOSTRACION, con una celda real del conjunto\n")
    d = pd.read_csv(os.path.join(RAIZ, "datos", "datasetglobal.csv"), low_memory=False)
    for q in ("NMC", "LFP"):
        p = cargar_modelo(None, q)
        vs = p["variables"]
        g = d[(d.quimica == q)].dropna(subset=vs + ["soh_pct"])
        s = g.sample(1, random_state=7).iloc[0]
        fila = pd.DataFrame([{v: s[v] for v in vs}])
        soh = float(p["modelo"].predict(fila)[0])
        print(f"--- {q}, celda {s.celda} de {s.fuente}, ciclo {int(s.ciclo)} ---")
        print(f"    valor real de laboratorio  {s.soh_pct:.1f} %")
        informe(p, q, vs, fila, soh)
        print()


if __name__ == "__main__":
    main()
