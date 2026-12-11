# -*- coding: utf-8 -*-
"""Limpia las tres fuentes de formato pouch y deja un CSV por fuente.

Que hace, en orden.
  1. Recorre las tres fuentes pouch con los lectores de `bateria.lectores_pouch`.
  2. Cada lector entrega una fila por celda y ciclo, ya con las variables
     adimensionales, el SoH limpio y el ciclo equivalente completo.
  3. Guarda un CSV por fuente en `proyecto/salida_pouch/` y uno juntando las
     tres, mas un resumen por celda para revisar a ojo que nada salio raro.

No junta las fuentes 18650 con las pouch. Eso es el paso siguiente, el que
arma `datasetglobal`, y se hace aparte para poder revisar estas tres solas.

Para correrlo:
    python3 proyecto/limpiar_pouch.py
"""
import os, sys, time
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bateria.lectores_pouch import LECTORES_POUCH, COLS

SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salida_pouch")
os.makedirs(SALIDA, exist_ok=True)


def main(solo=None):
    todo, resumen = [], []
    for fuente, lector in LECTORES_POUCH.items():
        if solo and fuente != solo:
            continue
        t0, partes = time.time(), []
        print(f"\n=== {fuente} ===", flush=True)
        for o in lector():
            partes.append(o)
            cel = o.celda.iloc[0]
            resumen.append(dict(fuente=fuente, celda=cel, quimica=o.quimica.iloc[0],
                formato=o.formato.iloc[0], nominal_Ah=o.nominal_Ah.iloc[0],
                ciclos=len(o), soh_max=o.soh_pct.max(), soh_min=o.soh_pct.min(),
                efc_max=o.efc.max(), dod_medio=o.dod_pct.mean(),
                t_media=o.temperatura_media_C.mean(),
                ce_media=o.eficiencia_coulombica_pct.mean()))
            print(f"  {cel:<28} {len(o):>6} ciclos   SoH {o.soh_pct.max():6.1f} ->"
                  f" {o.soh_pct.min():6.1f} %", flush=True)
        if not partes:
            print("  sin celdas utiles"); continue
        d = pd.concat(partes, ignore_index=True)[COLS]
        ruta = os.path.join(SALIDA, f"pouch_{fuente.replace('-', '_')}.csv")
        d.to_csv(ruta, index=False)
        todo.append(d)
        print(f"  -> {len(d)} filas, {d.celda.nunique()} celdas, "
              f"{time.time()-t0:.0f} s, {os.path.basename(ruta)}", flush=True)

    if not todo:
        print("\nno se genero nada"); return
    g = pd.concat(todo, ignore_index=True)
    g.to_csv(os.path.join(SALIDA, "pouch_todas.csv"), index=False)
    r = pd.DataFrame(resumen)
    r.to_csv(os.path.join(SALIDA, "resumen_por_celda.csv"), index=False)

    print("\n================ RESUMEN ================")
    print(f"filas {len(g)}   celdas {g.celda.nunique()}   fuentes {g.fuente.nunique()}")
    print("\npor fuente")
    print(g.groupby("fuente").agg(celdas=("celda", "nunique"), filas=("celda", "size"),
          soh_min=("soh_pct", "min"), soh_max=("soh_pct", "max")).to_string())
    print("\ncobertura por tramo de SoH (filas)")
    tramos = [(85, 110, "sobre 85"), (80, 85, "85 a 80"), (75, 80, "80 a 75"),
              (70, 75, "75 a 70"), (65, 70, "70 a 65"), (60, 65, "65 a 60"),
              (20, 60, "bajo 60")]
    for a, b, nom in tramos:
        m = g[(g.soh_pct >= a) & (g.soh_pct < b)]
        print(f"  {nom:<10} {len(m):>7} filas   {m.celda.nunique():>3} celdas   "
              f"{', '.join(sorted(m.fuente.unique())) or '-'}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
