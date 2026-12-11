# -*- coding: utf-8 -*-
"""Esquema completo, de la celda nueva al reciclaje.
Salida informe/figuras/Figura_esquema_segunda_vida.png
"""
import os, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAL = os.path.join(RAIZ, "Entregables", "09_Figuras_Informe", "Figura_7_1_recorrido_y_codo.png")
tab, curvas = pickle.load(open(os.path.join(RAIZ, "informe", "figuras",
                                            "codo_dos_modelos.pkl"), "rb"))
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc", "#c23b22"
AMAR = "#d9a521"
plt.rcParams["font.family"] = "Times New Roman"

# curvas medianas reales, una por quimica
F = np.linspace(0, 1, 160)
CUR, NCEL = {}, {}
for quim in ("NMC", "LFP"):
    acc = []
    for cel, (xc, ys, r, q, fu) in curvas.items():
        if q != quim:
            continue
        y = np.asarray(ys, float)
        if len(y) < 40 or y.max() < 92 or y.min() > 66:
            continue
        acc.append(np.interp(F, np.linspace(0, 1, len(y)), y))
    CUR[quim] = np.nanmedian(np.vstack(acc), axis=0)
    NCEL[quim] = len(acc)
    print(f"{quim}: {len(acc)} celdas, de {CUR[quim].max():.1f} a {CUR[quim].min():.1f}")
CODO = {"NMC": 90.1, "LFP": 92.1}
COL = {"NMC": AZUL, "LFP": NARANJA}

fig = plt.figure(figsize=(13.333, 8.4), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.966, "De la celda nueva al reciclaje, el recorrido completo",
         fontsize=19.5, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.928,
         "Curvas medianas reales, una por química, sobre las celdas que recorren toda la ventana de "
         "nueva hasta bajo 60%. Cada corte viene con su justificación medida.",
         fontsize=10.3, color=TINTA2, va="center")

ax = fig.add_axes([0.075, 0.545, 0.70, 0.345])
ax.set_facecolor("none")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.spines["left"].set_color(LINEA); ax.spines["bottom"].set_color(LINEA)

BANDAS = [(92, 102, "#eef2f6", "PRIMERA VIDA", TINTA2),
          (85, 92, "#e7eef7", "", TINTA2),
          (70, 85, "#e4f6ee", "SEGUNDA VIDA", AQUA),
          (60, 70, "#fcf3dd", "", AMAR),
          (40, 60, "#fbeae6", "RECICLAJE", ROJO)]
for lo, hi, col, _, _ in BANDAS:
    ax.axhspan(lo, hi, color=col, zorder=0)

for quim in ("LFP", "NMC"):
    ax.plot(F, CUR[quim], color=COL[quim], lw=2.8, zorder=5,
            label=f"{quim}, {NCEL[quim]} celdas")
for y, c, ls in ((85, AQUA, "-"), (70, AMAR, "-"), (60, ROJO, "-")):
    ax.axhline(y, color=c, lw=1.8, ls=ls, zorder=4)
for quim in ("NMC", "LFP"):
    yc = CODO[quim]
    xc = float(np.interp(yc, CUR[quim][::-1], F[::-1]))
    ax.plot([xc], [yc], marker="o", ms=10, color="#ffffff", mec=COL[quim], mew=2.4, zorder=7)
    ax.plot([0, xc], [yc, yc], color=COL[quim], lw=1.1, ls=(0, (4, 3)), zorder=3, alpha=0.7)

ax.annotate("EL CODO, y cae en distinto lugar\nNMC en 90%, LFP en 92%",
            xy=(float(np.interp(92.1, CUR["LFP"][::-1], F[::-1])), 92.1),
            xytext=(0.27, 99.0), fontsize=9.8, color=NAVY, fontweight="bold",
            linespacing=1.4, zorder=8,
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.5))
ax.text(0.105, 79.5, "según la celda, el codo\ncae entre 77% y 96%", fontsize=8.4,
        color=TINTA2, va="center", linespacing=1.4)
ax.annotate("y después se comportan distinto\nel LFP cae de golpe y luego se aplana,\n"
            "el NMC baja de forma pareja",
            xy=(0.58, 70.5), xytext=(0.47, 83.5), fontsize=9, color=TINTA,
            linespacing=1.45, zorder=8,
            arrowprops=dict(arrowstyle="->", color=TINTA2, lw=1.2))
lg = ax.legend(frameon=False, fontsize=9.6, loc="lower left", handlelength=1.2)
for t_ in lg.get_texts(): t_.set_color(TINTA)

ax.set_xlim(0, 1.0); ax.set_ylim(45, 104)
ax.set_xticks([]); ax.set_yticks([50, 60, 70, 85, 90, 92, 100])
ax.set_yticklabels(["50", "60", "70", "85", "90", "92", "100"], fontsize=10, color=TINTA)
ax.set_ylabel("Estado de salud, en %", fontsize=10.5, color=TINTA2)
ax.set_xlabel("vida de la celda, de nueva a retirada", fontsize=10, color=TINTA2)
ax.tick_params(length=0, colors=TINTA2)
ax.text(0.99, 98.5, "PRIMERA VIDA", fontsize=10, color=TINTA2, ha="right", fontweight="bold")
ax.text(0.99, 88, "degradación acelerada,\naún en primera vida", fontsize=8.8, color=TINTA2,
        ha="right", va="center", linespacing=1.4)
ax.text(0.99, 77.5, "SEGUNDA VIDA", fontsize=11, color=AQUA, ha="right", fontweight="bold")
ax.text(0.99, 65, "USO CONDICIONADO\nCON SEGUIMIENTO", fontsize=9.4, color="#9a7b1f",
        ha="right", va="center", fontweight="bold", linespacing=1.4)
ax.text(0.99, 52, "RECICLAJE", fontsize=11, color=ROJO, ha="right", fontweight="bold")

# ventana de estudio
ax.annotate("", xy=(0.014, 85), xytext=(0.014, 60), zorder=6,
            arrowprops=dict(arrowstyle="<->", color=NAVY, lw=2.2))
ax.text(0.040, 72.5, "VENTANA\nDE ESTUDIO", fontsize=8.6, color=NAVY, rotation=90,
        va="center", ha="center", fontweight="bold", linespacing=1.3)

# panel lateral
axR = fig.add_axes([0.80, 0.545, 0.165, 0.345]); axR.axis("off")
axR.set_xlim(0, 100); axR.set_ylim(0, 100)
axR.text(0, 100, "POR QUÉ CADA CORTE", fontsize=10, color=NAVY, fontweight="bold", va="top")
cortes = [("90 a 92%", GRIS, "el codo, 90% en NMC y\n92% en LFP. No sirve de\nfrontera, cae fuera"),
          ("85%", AQUA, "umbral industrial de\nretiro de primera vida"),
          ("70%", AMAR, "corte más alto con\nmenos de 5% de error"),
          ("60%", ROJO, "límite inferior de la\nventana estudiada")]
y = 90
for t, c, d in cortes:
    axR.add_patch(plt.Rectangle((0, y - 4), 2.6, 4, color=c, transform=axR.transData))
    axR.text(5.5, y, t, fontsize=11, color=TINTA, fontweight="bold", va="top")
    axR.text(5.5, y - 5.5, d, fontsize=8.4, color=TINTA2, va="top", linespacing=1.45)
    y -= 24

# tabla inferior
fig.text(0.035, 0.455, "LOS TRES DESTINOS Y SUS CONDICIONES", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
cols = [0.035, 0.145, 0.295, 0.60]
fig.text(cols[0], 0.418, "RANGO", fontsize=8.8, color=TINTA2, va="top", fontweight="bold")
fig.text(cols[1], 0.418, "DESTINO", fontsize=8.8, color=TINTA2, va="top", fontweight="bold")
fig.text(cols[2], 0.418, "QUÉ SIGNIFICA", fontsize=8.8, color=TINTA2, va="top", fontweight="bold")
fig.text(cols[3], 0.418, "CONDICIONES DE USO", fontsize=8.8, color=TINTA2, va="top", fontweight="bold")
filas = [("85% a 70%", AQUA, "Reutilizable\ncon condición",
          "Sirve para almacenamiento\nestacionario sin restricciones\nespeciales de seguimiento",
          "Operar entre 20% y 80% de carga. Da 5,7 años de servicio\ncontra 1,7 si se cicla entera. Temperatura controlada y\ncorriente de carga moderada"),
         ("70% a 60%", AMAR, "Uso condicionado\ncon seguimiento",
          "Sirve, con menos energía útil\npor ciclo y con la estimación\nmenos precisa",
          "Las mismas tres de arriba, más reensayo periódico, porque\nel error del modelo en esta zona sube de 1,7 a 7,0 puntos\nen NMC"),
         ("Bajo 60%", ROJO, "Reciclaje",
          "Fuera de la ventana estudiada.\nEl modelo no fue entrenado ahí",
          "Ninguna, la celda sale del circuito de reutilización")]
y = 0.388
for rango, col, dest, sig, cond in filas:
    fig.patches.append(plt.Rectangle((0.0265, y - 0.062), 0.005, 0.070, color=col,
                                     transform=fig.transFigure))
    fig.text(cols[0], y, rango, fontsize=10.2, color=TINTA, va="top", fontweight="bold")
    fig.text(cols[1], y, dest, fontsize=9.8, color=col, va="top", fontweight="bold", linespacing=1.4)
    fig.text(cols[2], y, sig, fontsize=9.2, color=TINTA2, va="top", linespacing=1.45)
    fig.text(cols[3], y, cond, fontsize=9.2, color=TINTA, va="top", linespacing=1.45)
    y -= 0.077

fig.text(0.035, 0.125,
         "Dos avisos. Sobre 85% la celda todavía sirve para su aplicación original, así que no es "
         "segunda vida y queda fuera del alcance de este trabajo.\n"
         "Y las 27 celdas de este gráfico no son el conjunto del proyecto, que tiene 526, son las "
         "únicas que registran el recorrido completo. De 105 celdas NMC\n"
         "con suficientes puntos, 95 nunca llegan a 66%, y de 237 LFP, 217 tampoco, porque los "
         "laboratorios detienen el ensayo cerca de 75 u 80%. Este gráfico\n"
         "muestra la FORMA del recorrido, no el tamaño del conjunto.",
         fontsize=8.8, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
