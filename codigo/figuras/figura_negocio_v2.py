# -*- coding: utf-8 -*-
"""Caso de negocio sobre el conjunto integrado. Salida informe/figuras/Figura_negocio_v2.png"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r = pd.read_csv(os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas", "07_valor_negocio.csv"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_negocio_v2.png")

NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc"
plt.rcParams["font.family"] = "Helvetica Neue"

MET = ["A ciegas", "Por el historial", "Con la herramienta"]
ETQ = ["A ciegas,\nsin medir", "Con el historial,\nciclos de uso", "Con la\nherramienta"]

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.955, "Qué aporta medir la celda frente a decidir con la ficha del equipo",
         fontsize=18.5, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.908,
         "Celdas mal clasificadas al decidir su destino, promediando todos los umbrales entre 62,5% "
         "y 83% de salud para no fijar uno. Validación cruzada\npor celda, quince mediciones. "
         "Conjunto integrado con ISU, 299 celdas en NMC y 227 en LFP. Menos es mejor.",
         fontsize=10.2, color=TINTA2, va="center", linespacing=1.5)

ax = fig.add_axes([0.175, 0.44, 0.46, 0.38])
ax.set_facecolor("none")
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color(LINEA)
pos = np.arange(3)[::-1].astype(float); alto = 0.33
nmc = [float(r[(r.quimica=="NMC") & (r.metodo==m)].mal_clasificadas_pct.iloc[0]) for m in MET]
lfp = [float(r[(r.quimica=="LFP") & (r.metodo==m)].mal_clasificadas_pct.iloc[0]) for m in MET]
ax.barh(pos + alto/2 + 0.02, nmc, height=alto, color=AZUL, label="NMC", zorder=3)
ax.barh(pos - alto/2 - 0.02, lfp, height=alto, color=NARANJA, label="LFP", zorder=3)
for p, v in list(zip(pos + alto/2 + 0.02, nmc)) + list(zip(pos - alto/2 - 0.02, lfp)):
    ax.text(v + 0.45, p, f"{v:.1f}%".replace(".", ","), va="center", fontsize=10,
            color=TINTA, fontweight="bold")
ax.set_yticks(pos); ax.set_yticklabels(ETQ, fontsize=10, color=TINTA)
ax.set_xlim(0, 31); ax.set_xticks([]); ax.set_ylim(-0.6, 2.6)
ax.tick_params(length=0)
lg = ax.legend(frameon=False, fontsize=10, ncol=2, loc="lower right",
               bbox_to_anchor=(1.0, 1.0), handlelength=0.9)
for t in lg.get_texts(): t.set_color(TINTA)

axR = fig.add_axes([0.675, 0.44, 0.29, 0.38]); axR.axis("off")
axR.set_xlim(0, 100); axR.set_ylim(0, 100)
axR.text(0, 100, "LOS DOS TIPOS DE ERROR", fontsize=10, color=NAVY, fontweight="bold", va="top")
axR.text(0, 91, "No cuestan lo mismo y se reportan aparte,\nporque el costo de cada uno lo fija\nel negocio y todavía no está asignado.",
         fontsize=9, color=TINTA2, va="top", linespacing=1.45)
y = 70
for q, col in (("NMC", AZUL), ("LFP", NARANJA)):
    z = r[(r.quimica == q) & (r.metodo == "Con la herramienta")].iloc[0]
    axR.text(0, y, q, fontsize=10.5, color=col, fontweight="bold", va="top")
    axR.text(4, y - 8, f"acepta de más   {z.acepta_de_mas_pct:.1f}%".replace(".", ","),
             fontsize=9.5, color=TINTA, va="top")
    axR.text(4, y - 15, f"rechaza de más  {z.rechaza_de_mas_pct:.1f}%".replace(".", ","),
             fontsize=9.5, color=TINTA, va="top")
    axR.text(4, y - 22, f"peor umbral     {z.peor_umbral_pct:.1f}%".replace(".", ","),
             fontsize=9.5, color=TINTA2, va="top")
    y -= 36

fig.text(0.035, 0.355, "QUÉ DICE, Y QUÉ NO", fontsize=11, color=NAVY, fontweight="bold", va="top")
fig.text(0.035, 0.312,
         "Medir la celda reduce las decisiones equivocadas de 18,2% a 6,8% en NMC y de 26,1% a 7,5% "
         "en LFP frente a no medir nada. Frente a decidir con\n"
         "los ciclos de uso, que es lo que hoy trae la ficha del equipo retirado, la mejora es de "
         "1,4 veces en NMC y 1,7 en LFP.",
         fontsize=10.2, color=TINTA, va="top", linespacing=1.5)
fig.text(0.035, 0.205,
         "La cifra es más modesta que la de versiones anteriores de este cálculo, y la razón es que "
         "ahora se mide con quince particiones en vez de una y sobre\n"
         "un conjunto más diverso, con ISU dentro. La anterior, de 2,2% en NMC, venía de una sola "
         "partición afortunada.",
         fontsize=10, color=TINTA2, va="top", linespacing=1.5)
fig.text(0.035, 0.095,
         "Aviso declarado. En ISU-ILCC y UConn-ILCC la columna de ciclo es el índice del punto de "
         "chequeo y no un conteo de ciclos. Es monótona con el uso,\n"
         "así que sirve como historial, pero no es la misma magnitud que en las otras fuentes.",
         fontsize=9.1, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
