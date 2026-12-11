# -*- coding: utf-8 -*-
"""Que se puede concluir de una celda concreta. Salida informe/figuras/Figura_semaforo.png"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pr = pd.read_csv(os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas",
                              "11_predicciones_fuera_de_muestra.csv"))
pr = pr[~pr.formato.astype(str).str.contains("pouch", case=False)]
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_semaforo.png")
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.957, "Dos semáforos, porque las dos químicas no se comportan igual",
         fontsize=19, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.912,
         "Probabilidad de que la celda esté realmente sobre 70% de salud, según lo que estime el "
         "modelo. Medido en celdas 18650 nunca vistas.",
         fontsize=10.3, color=TINTA2, va="center")

ax = fig.add_axes([0.075, 0.46, 0.55, 0.39])
ax.set_facecolor("none")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.spines["left"].set_color(LINEA); ax.spines["bottom"].set_color(LINEA)
UMB = {"NMC": (64.5, 71.0), "LFP": (65.5, 73.0)}
COL = {"NMC": AZUL, "LFP": NARANJA}
for q in ("NMC", "LFP"):
    lo, hi = UMB[q]
    ys_, xx = [], []
    for c in np.arange(63, 82.5, 1.0):
        z = pr[(pr.quimica == q) & (pr.pred.between(c - 1, c + 1))]
        if len(z) > 40:
            xx.append(c); ys_.append(100 * (z.soh_pct >= 70).mean())
    ax.plot(xx, ys_, color=COL[q], lw=2.6, marker="o", ms=4, label=q, zorder=4)
    ax.axvline(hi, color=COL[q], lw=1.6, ls=(0, (4, 3)), zorder=3)
    ax.text(hi + 0.12, 8 if q == "NMC" else 18, f"verde {q}\n{hi:.0f}%", fontsize=8.6,
            color=COL[q], fontweight="bold", va="bottom", linespacing=1.3)
ax.axhline(95, color=AQUA, lw=1.2, ls=(0, (4, 3)), zorder=2)
ax.text(63.3, 96.5, "95% de confianza", fontsize=8.8, color=AQUA, fontweight="bold")
ax.axhline(5, color=ROJO, lw=1.2, ls=(0, (4, 3)), zorder=2)
ax.axvline(70, color=NAVY, lw=1.4, zorder=3)
ax.set_xlim(63, 82); ax.set_ylim(-3, 105)
ax.set_xlabel("Lo que estima el modelo, en % de salud", fontsize=10.5, color=TINTA2)
ax.set_ylabel("Probabilidad de estar sobre 70% de verdad", fontsize=10.5, color=TINTA2)
ax.tick_params(labelsize=9.5, colors=TINTA2, length=0)
lg = ax.legend(frameon=False, fontsize=10.5, loc="center right")
for t in lg.get_texts(): t.set_color(TINTA)

axR = fig.add_axes([0.675, 0.46, 0.29, 0.39]); axR.axis("off")
axR.set_xlim(0, 100); axR.set_ylim(0, 100)
axR.text(0, 100, "DOS SEMÁFOROS, UNO POR QUÍMICA", fontsize=10, color=NAVY,
         fontweight="bold", va="top")
axR.text(0, 92, "Se comportan distinto, así que el umbral\nno puede ser el mismo. Los dos exigen\n"
                "95% de confianza.", fontsize=8.9, color=TINTA2, va="top", linespacing=1.45)
y = 72
for q, (lo, hi), res_ in (("NMC", UMB["NMC"], 99), ("LFP", UMB["LFP"], 83)):
    axR.text(0, y, q, fontsize=11.5, color=COL[q], fontweight="bold", va="top")
    for col, txt, dy in ((AQUA, f"ENTRA         sobre {hi:.0f}%", 7),
                         ("#9a7b1f", f"ENSAYAR    {lo:.1f} a {hi:.0f}%".replace(".", ","), 14),
                         (ROJO, f"NO ENTRA  bajo {lo:.1f}%".replace(".", ","), 21)):
        axR.add_patch(plt.Rectangle((0, y - dy - 3.2), 2.4, 3.2, color=col, transform=axR.transData))
        axR.text(5, y - dy, txt, fontsize=9.3, color=TINTA, va="top")
    axR.text(5, y - 28, f"decide sin ensayo el {res_}% de las veces",
             fontsize=8.8, color=TINTA2, va="top", fontweight="bold")
    y -= 38

fig.text(0.035, 0.375, "POR QUÉ DOS SEMÁFOROS Y NO UNO", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.332,
         "Las dos químicas no se degradan igual y el modelo no acierta igual en las dos, así que "
         "exigir la misma confianza obliga a cortar en distinto lugar.\n"
         "En NMC basta con que el modelo diga 71% para estar seguro, en LFP hace falta que diga 73%. "
         "Y la zona de duda del LFP es más ancha, 7,5 puntos contra 6,5.\n\n"
         "Eso cambia cuánto resuelve cada uno. En NMC la herramienta decide sola el 99% de las "
         "veces. En LFP el 83%, y el 17% restante va al ensayo completo.\n"
         "La razón es que en LFP el error del modelo es mayor, 2,27 puntos contra 1,89, y además "
         "hay muchas más celdas cerca del corte.",
         fontsize=10.1, color=TINTA, va="top", linespacing=1.5)
fig.text(0.035, 0.105,
         "Tu caso concreto. Una celda NMC estimada en 72% entra, porque pasa el umbral de 71%. Una "
         "celda LFP estimada en 72% NO alcanza el umbral de 73%,\n"
         "así que cae en zona de ensayo. Misma cifra, distinta decisión, y por eso los semáforos van "
         "separados.",
         fontsize=9.8, color=TINTA, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
