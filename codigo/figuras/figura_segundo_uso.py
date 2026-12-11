# -*- coding: utf-8 -*-
"""
El segundo uso definido sin necesitar un perfil de consumo del cliente.
Izquierda, los ciclos, que es la comparacion que engana.
Derecha, los anos de servicio a igual demanda diaria de energia.
Salida informe/figuras/Figura_segundo_uso.png
"""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_segundo_uso.png")

NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GRIS, LINEA, ROJO = "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"

VENT = ["Completa\n0 a 100%", "Amplia\n20 a 80%", "Estrecha\n40 a 60%"]
CICLOS = [607, 3459, 10078]
ANOS = [1.66, 5.69, 5.52]
COL = [GRIS, AQUA, AZUL]

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.955, "Los 16,6 veces más ciclos no son 16,6 veces más años de servicio",
         fontsize=19, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.907,
         "Celdas NMC idénticas a 25 °C y 0,5C que solo se diferencian en la ventana de carga en que se "
         "las opera, según los ensayos de Sandia (Preger et al., 2020).",
         fontsize=10.3, color=TINTA2, va="center")

def eje(x, w, titulo, color):
    ax = fig.add_axes([x, 0.515, w, 0.33])
    ax.set_facecolor("none")
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINEA)
    ax.tick_params(length=0, labelsize=9.5, colors=TINTA2)
    ax.set_title(titulo, fontsize=12, color=color, fontweight="bold", loc="left", pad=12)
    return ax

pos = np.arange(3)[::-1].astype(float)

ax1 = eje(0.065, 0.37, "Ciclos que aguanta hasta 80% de salud", NARANJA)
ax1.barh(pos, CICLOS, height=0.56, color=COL, zorder=3)
for p, v in zip(pos, CICLOS):
    ax1.text(v + 180, p, f"{v:,}".replace(",", "."), va="center", fontsize=11,
             color=TINTA, fontweight="bold")
ax1.set_yticks(pos); ax1.set_yticklabels(VENT, fontsize=10, color=TINTA)
ax1.set_xlim(0, 13400); ax1.set_xticks([])
ax1.set_ylim(-0.6, 2.6)
ax1.text(11000, 1.0, "16,6\nveces", fontsize=11, color=ROJO, fontweight="bold",
         ha="center", va="center", linespacing=1.3)

ax2 = eje(0.565, 0.37, "Años de servicio a igual demanda diaria de energía", AQUA)
ax2.barh(pos, ANOS, height=0.56, color=COL, zorder=3)
for p, v in zip(pos, ANOS):
    ax2.text(v + 0.12, p, f"{v:.1f}".replace(".", ",") + " años", va="center", fontsize=11,
             color=TINTA, fontweight="bold")
ax2.set_yticks(pos); ax2.set_yticklabels(["", "", ""])
ax2.set_xlim(0, 7.6); ax2.set_xticks([])
ax2.set_ylim(-0.6, 2.6)
ax2.plot([5.52, 5.52], [-0.35, 1.35], color=ROJO, lw=1.4, ls=(0, (4, 3)), zorder=5)
ax2.text(5.9, 0.5, "prácticamente\nempatan", fontsize=10.5, color=ROJO,
         fontweight="bold", va="center", linespacing=1.4)

fig.text(0.035, 0.455, "POR QUÉ, Y ES UNA LÍNEA", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.412,
         "Una celda operada entre 40% y 60% entrega una quinta parte de su capacidad en cada ciclo, "
         "así que para cubrir la misma energía diaria necesita cinco ciclos\n"
         "donde la de 20% a 80% necesita 1,67. Al dividir, los 16,6 veces más ciclos se convierten "
         "en 5,5 años contra 5,7, o sea nada.",
         fontsize=10.3, color=TINTA, va="top", linespacing=1.5)

fig.text(0.035, 0.315, "LA RECOMENDACIÓN, Y EL SUPUESTO QUE LA SOSTIENE", fontsize=11,
         color=NAVY, fontweight="bold", va="top")
fig.text(0.035, 0.272,
         "Operar entre 20% y 80% de carga. Entrega la misma energía total que la ventana estrecha, "
         "dura prácticamente lo mismo y exige tres veces menos operaciones\n"
         "de carga. Frente a ciclar la celda completa, triplica la vida de servicio.",
         fontsize=10.3, color=TINTA, va="top", linespacing=1.5)

fig.text(0.035, 0.185,
         "El único supuesto es que el servicio demanda una capacidad completa equivalente de energía "
         "al día, que es lo habitual en almacenamiento estacionario de ciclado\n"
         "diario. No hace falta el perfil de consumo de un cliente concreto, y si la demanda real "
         "fuera otra los años escalan en proporción y la recomendación no cambia,\n"
         "porque lo que se compara son tres ventanas bajo la misma demanda.",
         fontsize=10.1, color=TINTA2, va="top", linespacing=1.5)

fig.text(0.035, 0.072,
         "Aviso. Los 5,7 años quedan dentro del rango donde el envejecimiento por calendario empieza "
         "a pesar, así que la cifra es un techo de ciclado y no una garantía\n"
         "de vida (Lam et al., 2025, Joule 9(1), 101796).",
         fontsize=9.1, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
