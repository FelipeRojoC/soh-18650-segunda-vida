# -*- coding: utf-8 -*-
"""Donde cae el codo en cada fuente, y juntado por quimica.
Salida informe/figuras/Figura_codo_por_fuente.png
"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(RAIZ, "informe", "figuras", "codo_dos_modelos_por_celda.csv"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_codo_por_fuente.png")
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"

TOTALES = d.groupby(["quimica", "fuente"]).size().to_dict()
d = d.dropna(subset=["bw_soh_codo"])
_med = d.groupby(["quimica", "fuente"])["bw_soh_codo"].median()
orden = (pd.DataFrame([dict(quimica=q, fuente=f, bw_soh_codo=_med.get((q, f), np.nan))
                       for (q, f) in TOTALES])
           .sort_values(["quimica", "bw_soh_codo"], na_position="first"))

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.955, "Dónde cae el codo en cada fuente, y todas juntas",
         fontsize=19, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.907,
         "Cada punto es una celda. Método Bacon-Watts sobre la curva completa de cada una. La franja "
         "gris es la ventana de estudio, de 85% a 60% de salud.\nEl número de la derecha es en "
         "cuántas celdas de esa fuente se pudo detectar el codo, sobre el total de la fuente.",
         fontsize=10.3, color=TINTA2, va="center", linespacing=1.5)

ax = fig.add_axes([0.14, 0.415, 0.52, 0.435])
ax.set_facecolor("none")
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color(LINEA)
ax.axvspan(60, 85, color="#eef1f5", zorder=0)
rng = np.random.default_rng(3)
etq, ypos = [], []
for i, r in enumerate(orden.itertuples()):
    v = d[(d.quimica == r.quimica) & (d.fuente == r.fuente)]["bw_soh_codo"].dropna().to_numpy()
    y = len(orden) - 1 - i
    col = AZUL if r.quimica == "NMC" else NARANJA
    if len(v):
        ax.scatter(v, y + rng.normal(0, 0.09, len(v)), s=16, color=col, alpha=0.45,
                   edgecolors="none", zorder=3)
        ax.plot([np.median(v)], [y], marker="|", ms=22, color=NAVY, mew=2.4, zorder=5)
    else:
        ax.text(85.5, y, "sin codo detectable en ninguna celda", fontsize=9.2,
                color=ROJO, va="center", ha="left", style="italic")
    todas = TOTALES.get((r.quimica, r.fuente), 0)
    pc = 100 * len(v) / max(todas, 1)
    ax.text(100.5, y, f"{len(v)} de {todas}", fontsize=9,
            color=ROJO if pc < 60 else TINTA2, va="center", ha="left",
            fontweight="bold" if pc < 60 else "normal")
    etq.append(f"{r.fuente}"); ypos.append(y)
ax.axvline(85, color=NAVY, lw=1.8, zorder=4)
ax.set_yticks(ypos); ax.set_yticklabels(etq, fontsize=10, color=TINTA)
ax.set_xlim(70, 103.5); ax.set_ylim(-0.7, len(orden) - 0.3)
ax.set_xlabel("SoH al que ocurre el codo, en %", fontsize=10.5, color=TINTA2)
ax.tick_params(labelsize=9.5, colors=TINTA2, length=0)
ax.text(100.5, len(orden) - 0.15, "con codo detectable", fontsize=8.6, color=TINTA2, ha="left")
ax.text(84.4, len(orden) - 0.4, "inicio de la ventana", fontsize=9.2, color=NAVY,
        fontweight="bold", ha="right", va="center")
ax.set_title("Por fuente", fontsize=12, color=NAVY, fontweight="bold", loc="left", pad=10)

ax2 = fig.add_axes([0.72, 0.415, 0.245, 0.435])
ax2.set_facecolor("none")
for sp in ("top", "right"): ax2.spines[sp].set_visible(False)
ax2.spines["left"].set_color(LINEA); ax2.spines["bottom"].set_color(LINEA)
ax2.axvspan(60, 85, color="#eef1f5", zorder=0)
bins = np.arange(70, 101, 1.5)
for q, col in (("NMC", AZUL), ("LFP", NARANJA)):
    v = d[d.quimica == q]["bw_soh_codo"]
    ax2.hist(v, bins=bins, color=col, alpha=0.8, label=f"{q}, n={len(v)}", zorder=3)
    ax2.axvline(v.median(), color=col, lw=2, ls=(0, (3, 2)), zorder=5)
ax2.axvline(85, color=NAVY, lw=1.8, zorder=4)
ax2.set_xlim(70, 100)
ax2.set_xlabel("SoH del codo, en %", fontsize=10, color=TINTA2)
ax2.set_ylabel("celdas", fontsize=10, color=TINTA2)
ax2.tick_params(labelsize=9, colors=TINTA2, length=0)
lg = ax2.legend(frameon=False, fontsize=9.5, loc="upper left")
for t in lg.get_texts(): t.set_color(TINTA)
ax2.set_title("Todas juntas, por química", fontsize=12, color=NAVY, fontweight="bold",
              loc="left", pad=10)

fig.text(0.035, 0.318, "LO QUE SE VE, Y NO ES LO QUE ESPERÁBAMOS", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.275,
         "En LFP el codo está claramente fuera de la ventana. HUST lo tiene en 90,6% y MIT-Stanford "
         "en 93,5%, y de 216 celdas solo una cae dentro.\n\n"
         "En NMC el resultado está dividido. XJTU lo tiene en 93,3% y ninguna celda dentro, mientras "
         "UConn-ILCC lo tiene en 77,9% con 14 de 16 celdas dentro.\n\n"
         "Y lo más importante, que no estaba visto, EL CODO NO SIEMPRE EXISTE. En Ampère-Lyon "
         "no se detecta en ninguna de sus 20 celdas, y en Tongji solo en\n"
         "5 de 55, un 9%. Sobre 361 celdas medidas, en 85 no hay dos regímenes distinguibles.",
         fontsize=10.2, color=TINTA, va="top", linespacing=1.5)
fig.text(0.035, 0.058,
         "Esto refuerza la decisión de no anclar los tramos al codo. No se puede fijar una frontera "
         "en algo que no se detecta en una de cada cuatro celdas y que,\n"
         "donde sí se detecta, cae en lugares distintos según la fuente. ISU-ILCC no aparece porque "
         "sus celdas tienen unos quince puntos de chequeo y el ajuste necesita más.",
         fontsize=9.2, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
