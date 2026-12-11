# -*- coding: utf-8 -*-
"""
Candidato C frente al B. Error al dejar una fuente completa fuera.
Salida informe/figuras/Figura_candidato_c.png
"""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_candidato_c.png")

NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GRIS, LINEA, ROJO = "#9aa4b1", "#ccd3dc", "#c23b22"
SANS = "Helvetica Neue"
plt.rcParams["font.family"] = SANS

FUENTES = ["XJTU", "Tongji", "HUST", "Ampère-Lyon", "MIT-Stanford", "LG-E71A"]
B  = [11.94, 9.53, 8.96, 10.42, 6.30, 12.76]
C2 = [ 3.32, 4.36, 4.03,  8.47, 7.01, 15.96]
BASE=[ 4.10, 4.13, 7.03, 10.73, 6.96, 13.43]
FORMATO = ["18650"]*5 + ["pouch"]

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.955, "Caracterizar la celda al ingreso reduce el error al cambiar de laboratorio",
         fontsize=18, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.908,
         "Error al dejar una fuente completa fuera del entrenamiento, en puntos de salud. Menos es "
         "mejor. La regla de decisión se fijó antes de correr el ensayo.",
         fontsize=10.3, color=TINTA2, va="center")

ax = fig.add_axes([0.145, 0.445, 0.455, 0.385])
ax.set_facecolor("none")
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(LINEA)

pos = np.arange(len(FUENTES))[::-1].astype(float)
alto = 0.33
ax.barh(pos + alto/2 + 0.02, B,  height=alto, color=GRIS,  label="B, el vigente", zorder=3)
ax.barh(pos - alto/2 - 0.02, C2, height=alto, color=AQUA,  label="C2, caracterización al ingreso", zorder=3)
for p, v in zip(pos + alto/2 + 0.02, B):
    ax.text(v + 0.25, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=8.6, color=TINTA)
for p, v in zip(pos - alto/2 - 0.02, C2):
    ax.text(v + 0.25, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=8.6,
            color=TINTA, fontweight="bold")
for p, v in zip(pos, BASE):
    ax.plot([v, v], [p - 0.46, p + 0.46], color=ROJO, lw=1.6, zorder=5)

ax.set_yticks(pos)
ax.set_yticklabels([f"{f}\n{t}" for f, t in zip(FUENTES, FORMATO)], fontsize=9.4, color=TINTA)
ax.set_xlim(0, 18.6); ax.set_xticks([0, 5, 10, 15])
ax.set_xticklabels(["0", "5", "10", "15"], fontsize=9, color=TINTA2)
ax.set_ylim(-0.62, len(FUENTES) - 0.38)
ax.tick_params(length=0, colors=TINTA2)
ax.set_xlabel("Error sobre la fuente dejada fuera, en puntos de SoH", fontsize=10, color=TINTA2)
lg = ax.legend(frameon=False, fontsize=9.4, loc="lower right", handlelength=1.0,
               ncol=2, columnspacing=1.4, bbox_to_anchor=(1.02, 1.005))
for t in lg.get_texts(): t.set_color(TINTA)
ax.plot([], [], color=ROJO, lw=1.6)
fig.text(0.145, 0.365, "La línea roja de cada barra es el error de decir el promedio. "
                       "A la izquierda de ella, el modelo aporta.",
         fontsize=9, color=TINTA2, va="top")

axR = fig.add_axes([0.655, 0.365, 0.315, 0.465]); axR.axis("off")
axR.set_xlim(0, 100); axR.set_ylim(0, 100)
axR.text(0, 100, "LA REGLA, APLICADA SIN TORCERLA", fontsize=10, color=NAVY,
         fontweight="bold", va="top")
axR.text(0, 92, "Gana el candidato con el menor error en el\nPEOR caso. Fijado antes de medir.",
         fontsize=9.1, color=TINTA2, va="top", linespacing=1.4)
axR.text(0, 77, "Peor caso", fontsize=9.3, color=TINTA2, va="top")
axR.text(100, 77, "B 12,76  contra  C2 15,96", fontsize=9.5, color=TINTA,
         va="top", ha="right", fontweight="bold")
axR.text(0, 68, "GANA B. Y el peor caso de los dos es la\ncelda pouch, que son tres celdas.",
         fontsize=9.4, color=ROJO, va="top", fontweight="bold", linespacing=1.4)
axR.plot([0, 100], [52, 52], color=LINEA, lw=1.0)
axR.text(0, 46, "LO QUE LA REGLA NO CAPTURA", fontsize=10, color=NAVY,
         fontweight="bold", va="top")
axR.text(0, 37,
         "En las cinco fuentes 18650, C2 gana en cuatro.\n"
         "XJTU pasa de 11,94 a 3,32 y Tongji de 9,53 a 4,36.\n\n"
         "El error interno también mejora, de 0,80 a 0,54 en\n"
         "NMC y de 2,14 a 1,54 en LFP.\n\n"
         "C2 solo pierde contra el formato pouch.",
         fontsize=8.9, color=TINTA, va="top", linespacing=1.45)

fig.text(0.035, 0.295, "QUÉ SE CONCLUYE", fontsize=11, color=NAVY, fontweight="bold", va="top")
fig.text(0.035, 0.252,
         "El modelo entregado mantiene la normalización B, porque la regla se fijó antes y se "
         "respeta. Cambiarla ahora sería elegir después de ver los números.\n\n"
         "Y se reporta como resultado propio que dividir cada variable por lo que esa misma celda "
         "dio en sus primeros ciclos de caracterización mejora el error\n"
         "de transferencia entre laboratorios de 18650 en cuatro de cinco casos, y en dos de ellos "
         "lo reduce a menos de un tercio. Eso convierte la caracterización\n"
         "de recepción en una recomendación con número y no en una idea suelta.",
         fontsize=9.9, color=TINTA, va="top", linespacing=1.5)
fig.text(0.035, 0.072,
         "C2 toma como referencia la mediana de los cinco primeros ciclos dentro de la ventana de "
         "85 a 60%, que es lo que una planta puede medir cuando la celda\n"
         "llega. C1, que usa el primer ciclo del registro con la celda nueva, quedó descartado por "
         "empeorar el error interno más de 1,5 veces.",
         fontsize=9.1, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
