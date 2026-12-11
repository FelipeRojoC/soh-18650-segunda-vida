# -*- coding: utf-8 -*-
"""
Por que los tramos quedan en dos, con la frontera en 70% de SoH.
Muestra que el quiebre aparente de la tasa es composicion de fuentes y no fisica.
Entrada proyecto/salida_pouch/tramos_conjunto.pkl
Salida informe/figuras/Figura_tramos_elegidos.png
"""
import os, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res, = pickle.load(open(os.path.join(RAIZ, "proyecto", "salida_pouch", "tramos_conjunto.pkl"), "rb"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_tramos_elegidos.png")

NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GRIS, LINEA, ROJO = "#9aa4b1", "#ccd3dc", "#c23b22"
SANS = "Helvetica Neue"
plt.rcParams["font.family"] = SANS

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.957, "El codo no define los tramos, y la tasa tampoco. La frontera queda en 70%",
         fontsize=18.5, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.912,
         "Se probaron tres criterios para fijar la frontera. Dos se cayeron al verificarlos y el "
         "tercero resistió. Esto es el resultado de esa verificación.",
         fontsize=10.3, color=TINTA2, va="center")

COLS = {"Tongji": "#1f5fa8", "XJTU": AZUL, "UConn-ILCC": "#7fb3ea",
        "HUST": "#b84a1c", "MIT-Stanford": NARANJA, "Ampere-Lyon": "#f0a07a"}

for k, (q, x0) in enumerate([("NMC", 0.055), ("LFP", 0.375)]):
    ax = fig.add_axes([x0, 0.455, 0.255, 0.395])
    ax.set_facecolor("none")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(LINEA); ax.spines["bottom"].set_color(LINEA)
    T = res[q]["T"]
    T = T[T.soh.between(59, 87)]
    for fu, g in T.groupby("fuente"):
        p = g.groupby("soh").tasa_rel.median()
        n = g.groupby("soh").celda.nunique()
        p = p[n >= 8]
        if len(p) < 5: continue
        ax.plot(p.index, p.values, lw=2.0, color=COLS.get(fu, GRIS), label=fu, zorder=3)
    ax.axvline(70, color=NAVY, lw=1.6, zorder=4)
    ax.set_xlim(87, 59); ax.set_yscale("log")
    ax.set_xlabel("Estado de salud, en %", fontsize=9.6, color=TINTA2)
    if k == 0:
        ax.set_ylabel("Tasa de pérdida relativa", fontsize=9.6, color=TINTA2)
    ax.tick_params(labelsize=9, colors=TINTA2, length=0)
    ax.grid(axis="y", color=LINEA, lw=0.5, zorder=1); ax.set_axisbelow(True)
    ax.set_title(f"{q}, cada fuente por separado", fontsize=11.2,
                 color=AZUL if q == "NMC" else NARANJA, fontweight="bold", loc="left", pad=8)
    lg = ax.legend(frameon=False, fontsize=8.6, loc="lower left", handlelength=1.1,
                   labelspacing=0.25)
    for t in lg.get_texts(): t.set_color(TINTA)
    ax.text(70.6, ax.get_ylim()[1] * 0.70, "70%", fontsize=9, color=NAVY,
            fontweight="bold", ha="right")

fig.text(0.055, 0.405,
         "Las curvas terminan en distinto punto. Bajo 70% queda una sola fuente por química, "
         "UConn-ILCC en NMC y Ampère-Lyon en LFP, y sus tasas\n"
         "son mucho más bajas que las de las fuentes que desaparecen. El quiebre que aparece al "
         "juntarlas es ese relevo de población, no un cambio físico.",
         fontsize=9.6, color=TINTA, va="top", linespacing=1.5)

# --------------------------------------------------- panel derecho, el veredicto
axR = fig.add_axes([0.655, 0.455, 0.315, 0.395]); axR.axis("off")
axR.set_xlim(0, 100); axR.set_ylim(0, 100)
axR.text(0, 102, "LOS TRES CRITERIOS PROBADOS", fontsize=10, color=NAVY,
         fontweight="bold", va="top")
crit = [
 (False, "Codo de cada celda",
  "cae en la mediana en 92% de salud, fuera de la\nventana. Solo 7% de las celdas lo tienen dentro"),
 (False, "Quiebre de la tasa de pérdida",
  "da 74 y 70 en NMC y 76 y 72 en LFP al juntar\nfuentes. Dentro de una sola fuente no aparece"),
 (True,  "Cambio del orden de importancia",
  "la correlación de orden cae de 0,79 a 0,05 al\ncruzar 70%, verificado dentro de Ampère-Lyon sola"),
]
y = 90
for ok, nom, det in crit:
    axR.text(0, y, "SIRVE" if ok else "NO SIRVE", fontsize=8.4,
             color=AQUA if ok else ROJO, fontweight="bold", va="top")
    axR.text(0, y - 6, nom, fontsize=10, color=TINTA, fontweight="bold", va="top")
    axR.text(0, y - 12, det, fontsize=8.9, color=TINTA2, va="top", linespacing=1.4)
    y -= 31

# ------------------------------------------- banda inferior, tabla de tramos
axT = fig.add_axes([0.655, 0.085, 0.315, 0.24]); axT.axis("off")
axT.set_xlim(0, 100); axT.set_ylim(0, 100)
axT.text(0, 100, "LOS DOS TRAMOS", fontsize=10.5, color=NAVY, fontweight="bold", va="top")
axT.text(0, 80, "tramo", fontsize=8.8, color=TINTA2, va="top")
axT.text(50, 80, "rango", fontsize=8.8, color=TINTA2, va="top")
axT.text(80, 80, "NMC", fontsize=8.8, color=AZUL, va="top", ha="right", fontweight="bold")
axT.text(100, 80, "LFP", fontsize=8.8, color=NARANJA, va="top", ha="right", fontweight="bold")
yy = 64
for nom, rng, n, l in [("Alto", "85 a 70", "21.390", "63.980"),
                       ("Bajo", "70 a 60", "765", "17.344")]:
    axT.text(0, yy, nom, fontsize=10.5, color=TINTA, fontweight="bold", va="top")
    axT.text(50, yy, rng, fontsize=9.8, color=TINTA2, va="top")
    axT.text(80, yy, n, fontsize=9.8, color=TINTA, va="top", ha="right")
    axT.text(100, yy, l, fontsize=9.8, color=TINTA, va="top", ha="right")
    yy -= 19
axT.text(0, yy - 2, "ciclos dentro de cada tramo", fontsize=8.5, color=TINTA2, va="top")

fig.text(0.035, 0.305, "QUÉ SE REPORTA Y CÓMO", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.258,
         "Dos tramos de caracterización, alto de 85 a 70 y bajo de 70 a 60. Son los que sostienen\n"
         "cualquier afirmación sobre qué variable manda en cada fase, porque su frontera es la única\n"
         "verificada dentro de una sola fuente.\n\n"
         "La rejilla de cinco tramos de cinco puntos se mantiene solo para las tablas de cobertura y de\n"
         "error, declarada como división arbitraria de reporte y no como frontera física. Así se ve el\n"
         "gradiente sin afirmar que en esos cortes ocurra algo.",
         fontsize=9.9, color=TINTA, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
