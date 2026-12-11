# -*- coding: utf-8 -*-
"""
Lamina 16:9 que explica por que se quedaron esas nueve variables.
Izquierda, que paso con cada uno de los ocho parametros del anteproyecto.
Derecha, cuanta senal trae cada variable medida dentro de cada celda.
Cifras de proyecto/salida_pouch/normalizacion_dentro_vs_juntas.csv
Salida informe/figuras/Figura_seleccion_variables.png
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(RAIZ, "proyecto", "salida_pouch", "normalizacion_dentro_vs_juntas.csv")
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_seleccion_variables.png")

NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GRIS, LINEA = "#9aa4b1", "#ccd3dc"
SANS = "Helvetica Neue"
plt.rcParams["font.family"] = SANS

d = pd.read_csv(CSV)
d = d[d["conjunto"].isin(["NMC", "LFP"])]
rho = {(r.conjunto, r.variable): abs(r.rho_dentro) for r in d.itertuples()}

ORDEN = [
 ("razon_cv",                 "Razón CV"),
 ("tiempo_fase_cv_s",         "Duración fase CV"),
 ("pendiente_dvdt_media",     "Pendiente dV/dt media"),
 ("voltaje_medio_descarga_V", "Voltaje medio de descarga"),
 ("q_cv_frac",                "Carga en fase CV"),
 ("pendiente_dvdt_max",       "Pendiente dV/dt máxima"),
 ("c_rate_carga",             "Tasa de carga"),
 ("temperatura_C",            "Temperatura"),
 ("voltaje_min_V",            "Voltaje mínimo"),
]
CONDICION = {"c_rate_carga", "temperatura_C"}

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")

fig.text(0.035, 0.955, "Por qué quedaron estas nueve variables y no otras",
         fontsize=20, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.908,
         "El anteproyecto definió ocho parámetros. Cinco se descartaron con un criterio declarado antes de medir, "
         "y los tres que quedaron se desarrollan en nueve variables por ciclo.",
         fontsize=10.5, color=TINTA2, va="center")

# ------------------------------------------------- panel izquierdo, el filtro
axL = fig.add_axes([0.035, 0.045, 0.45, 0.825]); axL.axis("off")
axL.set_xlim(0, 100); axL.set_ylim(0, 100)

axL.text(0, 97, "LOS OCHO PARÁMETROS DEL ANTEPROYECTO", fontsize=10,
         color=NAVY, fontweight="bold", va="top")

filas = [
 (True,  "Voltajes de celda",            "entran el medio y el mínimo. El máximo lo fija\nel corte del protocolo y no varía"),
 (True,  "Corrientes y regímenes",       "entra la tasa de carga, declarada como\ncondición de ensayo y no como síntoma"),
 (True,  "Perfiles de temperatura",      "entra la temperatura, con la misma\nadvertencia de condición de ensayo"),
 (False, "Capacidades de carga y descarga", "el SoH se calcula con ellas. Usarlas es\ncopiar la respuesta"),
 (False, "Eficiencia coulómbica",        "es el cociente de las dos anteriores y su\nmediana medida es 0,9998"),
 (False, "Profundidad de descarga",      "solo varía en Sandia, que no entrena. En las\nsiete fuentes restantes es constante"),
 (False, "Número de ciclos acumulados",  "el modelo aprendería la trayectoria temporal\ny no la relación física"),
 (False, "Resistencia interna",          "solo la miden 2 de las 7 fuentes que entrenan"),
]
y = 91.0
for ok, nombre, razon in filas:
    col = AQUA if ok else GRIS
    axL.add_patch(FancyBboxPatch((0, y - 7.4), 3.0, 7.4, boxstyle="round,pad=0,rounding_size=0.6",
                                 facecolor=col, edgecolor="none"))
    axL.text(5.2, y - 1.4, nombre, fontsize=10.2, color=TINTA if ok else TINTA2,
             fontweight="bold" if ok else "normal", va="top")
    axL.text(5.2, y - 4.3, ("SE USA, " if ok else "SE DESCARTA, ") + razon,
             fontsize=8.3, color=TINTA2, va="top", linespacing=1.3)
    y -= 9.3

axL.plot([0, 100], [y + 1.0, y + 1.0], color=LINEA, lw=1.0)
axL.text(0, y - 2.6, "TRES PARÁMETROS SOBREVIVEN Y SE DESARROLLAN EN NUEVE VARIABLES",
         fontsize=9.6, color=NAVY, fontweight="bold", va="top")
axL.text(0, y - 6.6,
         "4 directas, voltaje medio, voltaje mínimo, temperatura y tasa de carga.\n"
         "5 derivadas de la forma de la curva, dos pendientes dV/dt y tres descriptores\n"
         "de la fase de voltaje constante de la carga.",
         fontsize=8.6, color=TINTA2, va="top", linespacing=1.4)

# ------------------------------------------- panel derecho, la senal medida
axR = fig.add_axes([0.565, 0.175, 0.385, 0.565])
axR.set_facecolor("none")
for s in ("top", "right", "left"):
    axR.spines[s].set_visible(False)
axR.spines["bottom"].set_color(LINEA)

pos = np.arange(len(ORDEN))[::-1].astype(float)
alto = 0.36
vn = [rho.get(("NMC", k), 0.0) for k, _ in ORDEN]
vl = [rho.get(("LFP", k), 0.0) for k, _ in ORDEN]
axR.barh(pos + alto / 2 + 0.02, vn, height=alto, color=AZUL, label="NMC", zorder=3)
axR.barh(pos - alto / 2 - 0.02, vl, height=alto, color=NARANJA, label="LFP", zorder=3)
for p, v in list(zip(pos + alto / 2 + 0.02, vn)) + list(zip(pos - alto / 2 - 0.02, vl)):
    axR.text(v + 0.015, p, f"{v:.2f}".replace(".", ","), va="center", ha="left",
             fontsize=8.0, color=TINTA, fontweight="bold")

etq = [n for _, n in ORDEN]
axR.set_yticks(pos); axR.set_yticklabels(etq, fontsize=9.3, color=TINTA)
for t, (k, _) in zip(axR.get_yticklabels(), ORDEN):
    if k in CONDICION:
        t.set_color(TINTA2); t.set_style("italic")
axR.set_xlim(0, 1.16); axR.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
axR.set_xticklabels(["0", "0,25", "0,50", "0,75", "1"], fontsize=8.5, color=TINTA2)
axR.set_ylim(-0.62, len(ORDEN) - 0.38)
axR.tick_params(length=0, pad=4)
axR.axvline(0.30, color=GRIS, lw=1.0, ls=(0, (4, 3)), zorder=2)

fig.text(0.565, 0.862, "Señal que trae cada variable, medida dentro de cada celda",
         fontsize=11.6, color=NAVY, fontweight="bold", va="center")
fig.text(0.565, 0.836,
         "Correlación de rangos de Spearman con el SoH, en valor absoluto,\n"
         "calculada celda por celda y resumida en la mediana. Cuanto más larga\n"
         "la barra, más informa esa variable sobre la salud de esa misma celda.",
         fontsize=8.8, color=TINTA2, va="top", linespacing=1.45)

lg = axR.legend(loc="lower right", bbox_to_anchor=(1.0, -0.005), frameon=False,
                fontsize=9, handlelength=0.9, handleheight=0.9, labelspacing=0.3)
for t in lg.get_texts():
    t.set_color(TINTA)

fig.text(0.565, 0.128,
         "En cursiva, las dos condiciones de ensayo. No son síntomas de degradación\n"
         "y al juntar celdas invierten su signo, por eso se declaran aparte. El voltaje\n"
         "mínimo queda bajo el umbral en las dos químicas y es la primera en salir.",
         fontsize=8.6, color=TINTA2, va="top", linespacing=1.45)

os.makedirs(os.path.dirname(SAL), exist_ok=True)
fig.savefig(SAL, facecolor="#ffffff", bbox_inches=None)
print("escrito", SAL)
