# -*- coding: utf-8 -*-
"""18650 contra pouch, las cuatro preguntas.
Salida informe/figuras/Figura_vs_formatos.png"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_vs_formatos.png")
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.957, "Cilíndrica contra pouch, cuatro preguntas distintas",
         fontsize=19, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.912,
         "Medido en NMC, que es la química donde conviven los dos formatos. 134 celdas cilíndricas de "
         "tres fuentes y 165 pouch de dos.",
         fontsize=10.3, color=TINTA2, va="center")

def eje(x, y, w, h, tit, col=NAVY):
    ax = fig.add_axes([x, y, w, h]); ax.set_facecolor("none")
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(LINEA)
    ax.tick_params(length=0, labelsize=9, colors=TINTA2)
    ax.set_title(tit, fontsize=10.8, color=col, fontweight="bold", loc="left", pad=9)
    return ax

# 1
ax = eje(0.085, 0.60, 0.175, 0.24, "1. Celda nueva del mismo formato")
ax.barh([1, 0], [1.60, 6.48], height=0.55, color=[AZUL, ROJO], zorder=3)
for p, v in zip([1, 0], [1.60, 6.48]):
    ax.text(v + 0.2, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=10,
            color=TINTA, fontweight="bold")
ax.set_yticks([1, 0]); ax.set_yticklabels(["18650", "pouch"], fontsize=9.5, color=TINTA)
ax.set_xlim(0, 8.6); ax.set_xticks([]); ax.set_ylim(-0.55, 1.55)

# 2
ax = eje(0.335, 0.60, 0.175, 0.24, "2. Dejando el formato fuera\n")
ax.barh([1, 0], [10.25, 12.20], height=0.3, color=[AZUL, ROJO], zorder=3, label="modelo")
ax.barh([1.33, 0.33], [9.88, 7.37], height=0.3, color=GRIS, zorder=3, label="línea base")
for p, v in zip([1, 0, 1.33, 0.33], [10.25, 12.20, 9.88, 7.37]):
    ax.text(v + 0.3, p, f"{v:.1f}".replace(".", ","), va="center", fontsize=9, color=TINTA)
ax.set_yticks([1.16, 0.16]); ax.set_yticklabels(["pouch\nfuera", "18650\nfuera"], fontsize=9, color=TINTA)
ax.set_xlim(0, 15.5); ax.set_xticks([]); ax.set_ylim(-0.4, 1.85)
lg = ax.legend(frameon=False, fontsize=8.4, loc="lower right", handlelength=0.9,
               ncol=2, bbox_to_anchor=(1.02, 1.0), columnspacing=1.1)
for t in lg.get_texts(): t.set_color(TINTA)

# 3
ax = eje(0.585, 0.60, 0.175, 0.24, "3. ¿El pouch estorba?", AQUA)
ax.barh([1, 0], [1.60, 1.62], height=0.55, color=[AQUA, GRIS], zorder=3)
for p, v in zip([1, 0], [1.60, 1.62]):
    ax.text(v + 0.03, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=10,
            color=TINTA, fontweight="bold")
ax.set_yticks([1, 0]); ax.set_yticklabels(["con pouch", "sin pouch"], fontsize=9.5, color=TINTA)
ax.set_xlim(0, 2.1); ax.set_xticks([]); ax.set_ylim(-0.55, 1.55)
ax.text(0.05, 1.42, "error sobre las MISMAS celdas 18650", fontsize=8.4, color=TINTA2)

# 4
ax = eje(0.835, 0.60, 0.13, 0.24, "4. Escalas", ROJO)
nn = ["pendiente\nmedia", "pendiente\nmáxima", "tasa de\ncarga", "voltaje\nmedio"]
rr = [0.05, 0.09, 0.40, 1.15]
ax.barh(range(4), rr, height=0.55, color=[ROJO, ROJO, NARANJA, AQUA], zorder=3)
for p, v in enumerate(rr):
    ax.text(v + 0.03, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=9,
            color=TINTA, fontweight="bold")
ax.axvline(1, color=NAVY, lw=1.3, zorder=4)
ax.set_yticks(range(4)); ax.set_yticklabels(nn, fontsize=8.4, color=TINTA)
ax.set_xlim(0, 1.6); ax.set_xticks([]); ax.set_ylim(-0.55, 3.55)
ax.text(1.04, 3.45, "igual", fontsize=8.2, color=NAVY, va="top")
fig.text(0.835, 0.575, "razón pouch sobre 18650 de la mediana", fontsize=8.4, color=TINTA2, va="top")

fig.text(0.035, 0.515, "LAS CUATRO RESPUESTAS", fontsize=11, color=NAVY, fontweight="bold", va="top")
fig.text(0.035, 0.472,
         "1.  En una celda nueva del mismo formato, el modelo da 1,60 puntos en cilíndrica y 6,48 en "
         "pouch. Es cuatro veces peor, y es la limitación principal.\n\n"
         "2.  Dejando un formato completo fuera, ninguno de los dos transfiere al otro. El modelo no "
         "le gana a predecir el promedio en ninguna de las dos direcciones.\n\n"
         "3.  Pero el pouch NO estorba. Entrenando con y sin él, el error sobre las mismas celdas "
         "cilíndricas es 1,60 contra 1,62. Por eso se mantiene en el conjunto,\n"
         "     aporta cobertura en la zona degradada y no cuesta nada donde el modelo ya funcionaba.\n\n"
         "4.  Y acá está la causa. Las pendientes dV/dt del pouch son 20 y 11 veces menores que las "
         "de la cilíndrica. El voltaje medio sí es comparable, con razón 1,15.",
         fontsize=10.1, color=TINTA, va="top", linespacing=1.5)

fig.text(0.035, 0.095,
         "LO QUE ESTO ABRE COMO TRABAJO FUTURO. La pendiente dV/dt se dejó en voltios por segundo, "
         "que depende de cuánto dura la descarga y por lo tanto del\n"
         "tamaño de la celda y del protocolo. Normalizarla por la duración de la descarga o por la "
         "tasa de corriente es la corrección más probable para que el\n"
         "modelo transfiera entre formatos, y no se alcanzó a medir en este trabajo.",
         fontsize=9.6, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
