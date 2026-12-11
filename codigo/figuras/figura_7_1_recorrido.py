# -*- coding: utf-8 -*-
"""Figura 7.1 del informe. Recorrido de la celda y ubicacion del codo por quimica.
Version limpia, sin texto explicativo, porque el informe la explica en el cuerpo."""
import os, pickle
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
SAL  = os.path.join(RAIZ, "Entregables", "09_Figuras_Informe", "Figura_7_1_recorrido_y_codo.png")
tab, curvas = pickle.load(open(os.path.join(RAIZ, "informe", "figuras", "codo_dos_modelos.pkl"), "rb"))

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 10.5,
    "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})
AZUL, NARANJA = "#2a78d6", "#eb6834"
CODO = {"NMC": 90.1, "LFP": 92.1}
COL  = {"NMC": AZUL, "LFP": NARANJA}

F = np.linspace(0, 1, 160)
CUR, NCEL = {}, {}
for quim in ("NMC", "LFP"):
    acc = []
    for cel, (xc, ys, r, q, fu) in curvas.items():
        if q != quim: continue
        y = np.asarray(ys, float)
        if len(y) < 40 or y.max() < 92 or y.min() > 66: continue
        acc.append(np.interp(F, np.linspace(0, 1, len(y)), y))
    CUR[quim] = np.nanmedian(np.vstack(acc), axis=0)
    NCEL[quim] = len(acc)

fig, ax = plt.subplots(figsize=(6.9, 4.0))
# bandas de destino
ax.axhspan(85, 100, color="#f2f4f7")
ax.axhspan(70, 85,  color="#e8f6f0")
ax.axhspan(60, 70,  color="#fdf5e1")
ax.axhspan(48, 60,  color="#fbeceb")
for y in (60, 70, 85):
    ax.axhline(y, color="#8a8a8a", lw=0.7)

for q in ("NMC", "LFP"):
    ax.plot(F, CUR[q], color=COL[q], lw=1.8, label="%s, %d celdas" % (q, NCEL[q]), zorder=4)
    xc = float(np.interp(-CODO[q], -CUR[q], F))   # la curva es decreciente
    ax.plot([xc], [CODO[q]], "o", mfc="white", mec=COL[q], mew=1.6, ms=7, zorder=5)

ax.annotate("Codo, 90% en NMC y 92% en LFP",
            xy=(0.085, 91.0), xytext=(0.30, 97.0), fontsize=9.5, color="#1d2430",
            arrowprops=dict(arrowstyle="->", color="#1d2430", lw=0.9), zorder=6)
ax.annotate("", xy=(0.022, 85), xytext=(0.022, 60),
            arrowprops=dict(arrowstyle="<->", color="#1d2430", lw=1.0))
ax.text(0.045, 72.5, "Ventana\nde estudio", fontsize=8.5, color="#1d2430",
        rotation=90, va="center", ha="center", linespacing=1.2)

for y, t, c in [(93.0, "Primera vida", "#55606f"),
                (77.0, "Segunda vida", "#13875f"),
                (66.5, "Uso condicionado", "#9a7b1f"),
                (57.5, "Reciclaje", "#b53a2c")]:
    ax.text(0.995, y, t, fontsize=9.5, color=c, ha="right", va="center", zorder=7,
            bbox=dict(boxstyle="square,pad=0.18", fc="white", ec="none", alpha=0.78))

ax.set_ylim(48, 100); ax.set_xlim(0, 1)
ax.set_yticks([50, 60, 70, 85, 90, 100])
ax.set_yticklabels(["50", "60", "70", "85", "90", "100"])
ax.set_xticks([])
ax.set_ylabel("Estado de salud, %")
ax.set_xlabel("Vida de la celda, de nueva a retirada")
ax.legend(loc="lower left", frameon=False, fontsize=9.5)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.savefig(SAL)
print("escrito", SAL, "| NMC", NCEL["NMC"], "LFP", NCEL["LFP"])
