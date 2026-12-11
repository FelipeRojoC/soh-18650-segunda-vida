# -*- coding: utf-8 -*-
"""Figura 7.4. Anos de servicio esperados por cada 100 celdas, segun como se decide
el destino y segun la ventana en que se opera la celda."""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
TAB  = os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas", "07_valor_negocio.csv")
SAL  = os.path.join(RAIZ, "Entregables", "09_Figuras_Informe", "Figura_7_4_valor_combinado.png")

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 10.5,
    "axes.edgecolor": "#444444", "axes.linewidth": 0.8, "axes.grid": True,
    "grid.color": "#d9d9d9", "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight"})
NMC_C, LFP_C = "#2a78d6", "#eb6834"

ANOS = {"Ventana completa, 0% a 100%": 1.66, "Ventana amplia, 20% a 80%": 5.69}
d = pd.read_csv(TAB)
met = ["A ciegas", "Por el historial", "Con la herramienta"]
etq = ["A ciegas,\nsin medir", "Por el historial\nde la ficha", "Con la\nherramienta"]

fig, ax = plt.subplots(figsize=(6.6, 3.6))
x = np.arange(3); w = 0.2
filas = []
for i, (q, c) in enumerate([("NMC", NMC_C), ("LFP", LFP_C)]):
    s = d[d.quimica == q].set_index("metodo").reindex(met)
    bien = 100 - s.mal_clasificadas_pct.values          # celdas al destino correcto, de cada 100
    for j, (vent, anos) in enumerate(ANOS.items()):
        v = bien * anos
        pos = x + (i - 0.5) * 2 * w + (j - 0.5) * w
        ax.bar(pos, v, w, color=c, alpha=1.0 if j else 0.45,
               hatch="" if j else "//", edgecolor="white", linewidth=0.6)
        for xi, vv in zip(pos, v):
            ax.text(xi, vv + 6, "%d" % round(vv), ha="center", va="bottom", fontsize=8)
        for k, m_ in enumerate(met):
            filas.append([q, m_, vent, round(bien[k], 2), round(v[k])])

ax.set_xticks(x); ax.set_xticklabels(etq)
ax.set_ylabel("Años de servicio por cada 100 celdas")
ax.set_title("El valor sale de dos decisiones, a qué destino va la celda y cómo se la opera")
h = [plt.Rectangle((0,0),1,1, fc=NMC_C), plt.Rectangle((0,0),1,1, fc=LFP_C),
     plt.Rectangle((0,0),1,1, fc="#777777"), plt.Rectangle((0,0),1,1, fc="#777777", alpha=0.45, hatch="//")]
ax.legend(h, ["NMC", "LFP", "Operada entre 20% y 80%", "Operada de 0% a 100%"],
          ncol=2, fontsize=9, loc="upper left")
ax.set_ylim(0, 700)
ax.text(0.005, -0.30,
 "Cada barra es el número de celdas que llega al destino correcto multiplicado por los años que esa celda "
 "sostiene en su\nventana de operación. Decidir mejor aporta un 14%, operar en la ventana amplia aporta 3,4 "
 "veces, y las dos juntas casi cuadruplican el resultado.",
 transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
fig.savefig(SAL)
print("escrito", SAL)
pd.DataFrame(filas, columns=["quimica","metodo","ventana","celdas_correctas","anos_por_100"]).to_csv(
    os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas", "14_valor_combinado.csv"), index=False)
print(pd.DataFrame(filas, columns=["quimica","metodo","ventana","bien","anos"]).to_string(index=False))
