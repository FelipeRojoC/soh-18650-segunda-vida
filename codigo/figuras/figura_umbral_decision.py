# -*- coding: utf-8 -*-
"""Fiabilidad de cada frontera de decision posible.
Salida informe/figuras/Figura_umbral_decision.png"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas",
                             "07b_valor_negocio_por_umbral.csv"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_umbral_decision.png")
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.955, "La frontera no sale de la física, sale de dónde la decisión es fiable",
         fontsize=18.5, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.907,
         "Celdas mal clasificadas al cortar en cada umbral posible, con la herramienta. Validación "
         "cruzada por celda, quince mediciones. Menos es mejor.",
         fontsize=10.3, color=TINTA2, va="center")

ax = fig.add_axes([0.075, 0.44, 0.60, 0.40])
ax.set_facecolor("none")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.spines["left"].set_color(LINEA); ax.spines["bottom"].set_color(LINEA)
ax.axhspan(0, 5, color="#eaf7f1", zorder=0)
h = d[d.metodo == "Con la herramienta"]
for q, col in (("NMC", AZUL), ("LFP", NARANJA)):
    z = h[h.quimica == q].sort_values("umbral")
    ax.plot(z.umbral, z.mal_pct, color=col, lw=2.4, label=q, zorder=4)
ax.axvline(70, color=NAVY, lw=1.8, zorder=5)
ax.axhline(5, color=AQUA, lw=1.2, ls=(0, (4, 3)), zorder=3)
ax.set_xlim(62.5, 83); ax.set_ylim(0, 16)
ax.set_xlabel("Umbral de decisión, en % de estado de salud", fontsize=10.5, color=TINTA2)
ax.set_ylabel("Celdas mal clasificadas, en %", fontsize=10.5, color=TINTA2)
ax.tick_params(labelsize=9.5, colors=TINTA2, length=0)
ax.grid(axis="y", color=LINEA, lw=0.5, zorder=1); ax.set_axisbelow(True)
lg = ax.legend(frameon=False, fontsize=10.5, loc="upper left")
for t in lg.get_texts(): t.set_color(TINTA)
ax.text(70.4, 15.2, "70%", fontsize=10.5, color=NAVY, fontweight="bold", va="top")
ax.text(63.2, 5.6, "por debajo de 5% de error", fontsize=9.5, color=AQUA, fontweight="bold")

axR = fig.add_axes([0.70, 0.44, 0.265, 0.40]); axR.axis("off")
axR.set_xlim(0, 100); axR.set_ylim(0, 100)
axR.text(0, 100, "DÓNDE CORTAR Y QUÉ CUESTA", fontsize=10, color=NAVY, fontweight="bold", va="top")
filas = [("65%", "2,7", "3,1"), ("70%", "4,1", "4,1"), ("75%", "8,3", "8,1"), ("80%", "11,0", "13,7")]
axR.text(0, 88, "corte", fontsize=8.8, color=TINTA2, va="top")
axR.text(55, 88, "NMC", fontsize=8.8, color=AZUL, va="top", ha="right", fontweight="bold")
axR.text(95, 88, "LFP", fontsize=8.8, color=NARANJA, va="top", ha="right", fontweight="bold")
y = 79
for u, a, b in filas:
    col = TINTA if u != "70%" else NAVY
    peso = "bold" if u == "70%" else "normal"
    axR.text(0, y, u, fontsize=10.5, color=col, va="top", fontweight=peso)
    axR.text(55, y, a + "%", fontsize=10, color=col, va="top", ha="right", fontweight=peso)
    axR.text(95, y, b + "%", fontsize=10, color=col, va="top", ha="right", fontweight=peso)
    y -= 11
axR.plot([0, 95], [y + 3, y + 3], color=LINEA, lw=1.0)
axR.text(0, y - 3,
         "El 70% es el corte más alto que\nmantiene el error bajo 5% en las\ndos químicas, y da el mismo\nnúmero en ambas, 4,1%.",
         fontsize=9.4, color=TINTA, va="top", linespacing=1.5, fontweight="bold")

fig.text(0.035, 0.355, "POR QUÉ CORTAR ARRIBA ES MENOS FIABLE", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.312,
         "Porque las celdas no están repartidas parejo. La mayoría se concentra entre 75% y 85% de "
         "salud, así que un corte ahí deja muchísimas celdas muy cerca\n"
         "de la línea, y un error de dos puntos basta para cambiarlas de lado. Más abajo hay menos "
         "celdas cerca del corte, y por eso la decisión es más limpia.",
         fontsize=10.2, color=TINTA, va="top", linespacing=1.5)

fig.text(0.035, 0.205, "QUÉ SE HACE ENTONCES CON LOS TRAMOS", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.162,
         "Dejan de justificarse por la física y pasan a justificarse por la fiabilidad de la "
         "decisión. No se busca dónde la celda cambia de comportamiento,\n"
         "porque está medido que no cambia, sino dónde la herramienta se equivoca menos al separar. "
         "La frontera de 70% sobrevive, con otra justificación y mejor\n"
         "sustentada, y además coincide con el umbral que la industria usa para retirar una batería "
         "de su primera vida.",
         fontsize=10.2, color=TINTA, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
