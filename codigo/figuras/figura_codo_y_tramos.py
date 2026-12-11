# -*- coding: utf-8 -*-
"""
Donde cae el codo y si sirve como frontera de los tramos.
Entrada informe/figuras/codo_dos_modelos_por_celda.csv
Salida informe/figuras/Figura_codo_fuera_de_ventana.png
"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = pd.read_csv(os.path.join(RAIZ, "informe", "figuras", "codo_dos_modelos_por_celda.csv"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_codo_fuera_de_ventana.png")

NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, GRIS, LINEA = "#2a78d6", "#eb6834", "#9aa4b1", "#ccd3dc"
SANS = "Helvetica Neue"
plt.rcParams["font.family"] = SANS

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.04, 0.955, "El codo ocurre antes de la ventana que estudia el trabajo",
         fontsize=20, color=NAVY, fontweight="bold", va="center")
fig.text(0.04, 0.905,
         "Posición del codo de cada celda, medida con dos métodos independientes sobre 361 celdas. "
         "La franja gris es la ventana de 85% a 60% de SoH.",
         fontsize=10.5, color=TINTA2, va="center")

ax = fig.add_axes([0.055, 0.40, 0.56, 0.44])
ax.set_facecolor("none")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.spines["left"].set_color(LINEA); ax.spines["bottom"].set_color(LINEA)

ax.axvspan(60, 85, color="#eef1f5", zorder=1)
bins = np.arange(70, 101, 1.5)
for q, col in [("NMC", AZUL), ("LFP", NARANJA)]:
    v = d.loc[d.quimica == q, "bw_soh_codo"].dropna()
    ax.hist(v, bins=bins, color=col, alpha=0.85, label=f"{q}, n={len(v)}", zorder=3)
ax.axvline(85, color=NAVY, lw=1.6, zorder=4)
ax.text(85.4, ax.get_ylim()[1] * 0.96, "inicio de la ventana, 85%", fontsize=9,
        color=NAVY, va="top", ha="left", fontweight="bold")
ax.text(72.5, ax.get_ylim()[1] * 0.96, "ventana estudiada\n85% a 60%", fontsize=9,
        color=TINTA2, va="top", ha="center")
ax.set_xlabel("SoH al que ocurre el codo, en %", fontsize=10, color=TINTA2)
ax.set_ylabel("celdas", fontsize=10, color=TINTA2)
ax.set_xlim(70, 100)
ax.tick_params(labelsize=9, colors=TINTA2, length=0)
ax.grid(axis="y", color=LINEA, lw=0.6, zorder=0)
ax.set_axisbelow(True)
lg = ax.legend(frameon=False, fontsize=9.5, loc="upper left", bbox_to_anchor=(0.005, 0.80))
for t in lg.get_texts(): t.set_color(TINTA)
ax.set_title("Método Bacon-Watts", fontsize=11.5, color=NAVY, fontweight="bold",
             loc="left", pad=10)

# panel de cifras
axN = fig.add_axes([0.66, 0.40, 0.30, 0.44]); axN.axis("off")
axN.set_xlim(0, 100); axN.set_ylim(0, 100)
axN.text(0, 100, "LO QUE DICEN LOS DOS MÉTODOS", fontsize=10, color=NAVY,
         fontweight="bold", va="top")
filas = []
for col, nom in [("bw_soh_codo", "Bacon-Watts"), ("geo_soh_codo", "Geométrico")]:
    v = d[col].dropna()
    dentro = int(((v <= 85) & (v >= 60)).sum())
    filas.append((nom, len(v), v.median(), dentro, 100 * dentro / len(v)))
y = 88
for nom, n, med, dentro, pc in filas:
    axN.text(0, y, nom, fontsize=11, color=TINTA, fontweight="bold", va="top")
    axN.text(0, y - 6, f"Codo en la mediana   {med:.1f}% de SoH".replace(".", ","),
             fontsize=9.6, color=TINTA2, va="top")
    axN.text(0, y - 11.5, f"Celdas medidas   {n}", fontsize=9.6, color=TINTA2, va="top")
    axN.text(0, y - 17, f"Con el codo dentro de la ventana   {dentro}  ({pc:.0f}%)",
             fontsize=9.6, color=NARANJA, va="top", fontweight="bold")
    y -= 30
axN.plot([0, 100], [y + 6, y + 6], color=LINEA, lw=1.0)
axN.text(0, y, "Los dos métodos coinciden. El codo cae cerca\n"
               "de 92% de SoH, trece puntos por encima del\n"
               "inicio de la ventana.", fontsize=9.8, color=TINTA, va="top",
         linespacing=1.5)

# conclusion
fig.text(0.055, 0.30, "QUÉ SIGNIFICA PARA LOS TRAMOS", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.055, 0.255,
         "El codo no sirve como frontera interna, porque ya ocurrió antes de que empiece la ventana. "
         "Toda la ventana de 85% a 60% está\n"
         "después del codo, o sea el trabajo caracteriza el régimen acelerado completo y no la "
         "transición hacia él.\n\n"
         "La frontera de los tramos se mantiene en 70% de SoH, y se sostiene en el cambio del orden "
         "de importancia, que cae de 0,79 a 0,05\n"
         "de correlación de orden al cruzar ese punto, verificado dentro de una sola fuente para "
         "descartar que sea efecto del laboratorio.",
         fontsize=10.2, color=TINTA, va="top", linespacing=1.55)
fig.text(0.055, 0.075,
         "Dos avisos. El codo se midió sobre la curva completa de cada celda, incluidos los ciclos "
         "sobre 85% que no entran al entrenamiento.\n"
         "Y 85 celdas de las 361 no permiten ajustar Bacon-Watts porque su curva no tiene dos "
         "regímenes distinguibles.",
         fontsize=9.3, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
