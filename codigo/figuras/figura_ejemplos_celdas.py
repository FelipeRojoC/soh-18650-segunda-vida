# -*- coding: utf-8 -*-
"""Seis celdas reales, estimadas sin que el modelo las hubiera visto.
Salida informe/figuras/Figura_ejemplos_celdas.png"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pr = pd.read_csv(os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas",
                              "11_predicciones_fuera_de_muestra.csv"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_ejemplos_celdas.png")
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"

EJ = [("NMC", "Tongji", "CY35-05_1-#1", "18650"),
      ("NMC", "XJTU", "Batch-4__R3_battery-6", "18650"),
      ("NMC", "UConn-ILCC", "cell_29", "18650"),
      ("LFP", "HUST", "10-6", "18650"),
      ("LFP", "Ampere-Lyon", "Cell5a", "18650"),
      ("NMC", "LG-E71A", "rc04", "pouch")]

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.957, "Seis celdas reales, estimadas sin que el modelo las hubiera visto nunca",
         fontsize=18.5, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.912,
         "Cada panel es una celda completa. La línea gris es el valor medido en laboratorio y los "
         "puntos de color son la estimación del modelo.\nLa celda estaba fuera del entrenamiento en "
         "el pliegue que la estimó, así que es lo que el modelo haría con una celda nueva.",
         fontsize=10.2, color=TINTA2, va="center", linespacing=1.5)

for k, (q, fu, cel, fmt) in enumerate(EJ):
    fil, col = divmod(k, 3)
    ax = fig.add_axes([0.055 + col * 0.325, 0.545 - fil * 0.275, 0.245, 0.205])
    ax.set_facecolor("none")
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(LINEA); ax.spines["bottom"].set_color(LINEA)
    z = pr[(pr.quimica == q) & (pr.fuente == fu) & (pr.celda == cel)].sort_values("ciclo")
    c = AZUL if q == "NMC" else NARANJA
    if fmt == "pouch": c = ROJO
    ax.plot(z.ciclo, z.soh_pct, color=GRIS, lw=2.4, zorder=2, label="laboratorio")
    ax.scatter(z.ciclo, z.pred, s=7, color=c, alpha=0.6, zorder=3, label="modelo")
    err = float(np.sqrt(np.mean((z.soh_pct - z.pred) ** 2)))
    ax.set_title(f"{fu}, {q}" + (", pouch" if fmt == "pouch" else ""),
                 fontsize=10, color=c, fontweight="bold", loc="left", pad=6)
    ax.text(0.98, 0.93, f"error {err:.2f}".replace(".", ","), transform=ax.transAxes,
            ha="right", va="top", fontsize=9.5, color=TINTA, fontweight="bold")
    ax.text(0.98, 0.04, f"{len(z)} ciclos", transform=ax.transAxes, ha="right", va="bottom",
            fontsize=8.2, color=TINTA2)
    ax.tick_params(labelsize=8.5, colors=TINTA2, length=0)
    ax.set_ylim(57, 88)
    if col == 0: ax.set_ylabel("salud, %", fontsize=9, color=TINTA2)
    if fil == 1: ax.set_xlabel("ciclo", fontsize=8.5, color=TINTA2, labelpad=1)
    if k == 0:
        lg = ax.legend(frameon=False, fontsize=8.6, loc="lower left")
        for t in lg.get_texts(): t.set_color(TINTA)

fig.text(0.035, 0.185, "QUÉ MIRAR EN ESTOS SEIS PANELES", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.145,
         "Los cinco primeros son celdas cilíndricas, con errores de 1,30 a 3,11 puntos. El sexto es "
         "la celda pouch de 69,5 Ah y se despega, con 5,02, que es la limitación que el trabajo declara.\n\n"
         "Y se nota algo que no sale en ninguna tabla. El modelo sigue bien la FORMA de la curva "
         "incluso cuando se desvía en el nivel, como en HUST, donde va plano mientras el\n"
         "laboratorio baja. Para ordenar un lote basta con acertar el orden, para certificar una "
         "celda hace falta acertar el nivel. El trabajo sirve para lo primero y no para lo segundo.",
         fontsize=10, color=TINTA, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
