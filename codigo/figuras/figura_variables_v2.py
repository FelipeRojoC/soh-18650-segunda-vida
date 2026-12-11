# -*- coding: utf-8 -*-
"""Las dos correlaciones que no son lo mismo, y la importancia medida.
Salida informe/figuras/Figura_variables_v2.png
"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas")
cor = pd.read_csv(os.path.join(T, "10_correlacion_con_soh_dentro_de_celda.csv"))
imp = pd.read_csv(os.path.join(T, "04_importancia.csv"))
SAL = os.path.join(RAIZ, "informe", "figuras", "Figura_variables_v2.png")
NAVY, TINTA, TINTA2 = "#14243a", "#1d2430", "#55606f"
AZUL, NARANJA, AQUA, GRIS, LINEA, ROJO = "#2a78d6", "#eb6834", "#1baf7a", "#9aa4b1", "#ccd3dc", "#c23b22"
plt.rcParams["font.family"] = "Helvetica Neue"
BONITO = {"voltaje_medio_descarga_V": "voltaje medio de descarga", "voltaje_min_V": "voltaje mínimo",
          "pendiente_dvdt_media": "pendiente dV/dt media", "pendiente_dvdt_max": "pendiente dV/dt máxima",
          "temperatura_C": "temperatura", "c_rate_carga": "tasa de carga",
          "tiempo_fase_cv_s": "duración de la fase CV", "razon_cv": "razón CV",
          "q_cv_frac": "carga en fase CV"}
cor["nombre"] = cor.variable.map(BONITO)

fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
fig.patch.set_facecolor("#ffffff")
fig.text(0.035, 0.957, "Las dos correlaciones que no son lo mismo, y qué midió cada una",
         fontsize=18.5, color=NAVY, fontweight="bold", va="center")
fig.text(0.035, 0.912,
         "Hay dos preguntas distintas que se responden con correlación, y confundirlas es un error "
         "común. Una sirve, la otra avisa de un problema.",
         fontsize=10.3, color=TINTA2, va="center")

# panel A, correlacion con el SoH
axA = fig.add_axes([0.195, 0.47, 0.335, 0.355])
for sp in ("top", "right", "left"): axA.spines[sp].set_visible(False)
axA.spines["bottom"].set_color(LINEA); axA.set_facecolor("none")
z = cor.sort_values("rho_dentro")
pos = np.arange(len(z))
cols = [AZUL if q == "NMC" else NARANJA for q in z.quimica]
axA.barh(pos, z.rho_dentro, height=0.68, color=cols, zorder=3)
for p, v in zip(pos, z.rho_dentro):
    axA.text(v + 0.018, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=8.4, color=TINTA)
axA.set_yticks(pos)
axA.set_yticklabels([f"{n}" for n in z.nombre], fontsize=8.4, color=TINTA)
axA.set_xlim(0, 1.15); axA.set_xticks([0, 0.5, 1.0]); axA.set_xticklabels(["0", "0,5", "1"], fontsize=8.5)
axA.tick_params(colors=TINTA2, length=0)
axA.set_title("A. Correlación de cada variable CON el SoH\ndentro de cada celda",
              fontsize=10.6, color=AQUA, fontweight="bold", loc="left", pad=10, linespacing=1.4)
fig.text(0.195, 0.435, "ESTA SÍ SIRVE. Dice si la variable lleva señal sobre el estado de esa celda.",
         fontsize=9.2, color=AQUA, fontweight="bold", va="top")

# panel B, correlacion entre variables
axB = fig.add_axes([0.70, 0.47, 0.265, 0.355])
for sp in ("top", "right", "left"): axB.spines[sp].set_visible(False)
axB.spines["bottom"].set_color(LINEA); axB.set_facecolor("none")
pares = [("pendiente media\ncontra máxima, NMC", 0.978), ("duración CV\ncontra razón CV, LFP", 0.943),
         ("duración CV\ncontra carga CV, LFP", 0.885), ("razón CV\ncontra carga CV, LFP", 0.877),
         ("v. medio contra\npendiente media, LFP", 0.834)]
pb = np.arange(len(pares))[::-1]
axB.barh(pb, [v for _, v in pares], height=0.6, color=ROJO, alpha=0.85, zorder=3)
for p, (_, v) in zip(pb, pares):
    axB.text(v + 0.02, p, f"{v:.2f}".replace(".", ","), va="center", fontsize=8.6,
             color=TINTA, fontweight="bold")
axB.set_yticks(pb); axB.set_yticklabels([n for n, _ in pares], fontsize=8.2, color=TINTA)
axB.set_xlim(0, 1.15); axB.set_xticks([0, 0.5, 1.0]); axB.set_xticklabels(["0", "0,5", "1"], fontsize=8.5)
axB.tick_params(colors=TINTA2, length=0)
axB.set_title("B. Correlación ENTRE variables\nunas con otras",
              fontsize=10.6, color=ROJO, fontweight="bold", loc="left", pad=10, linespacing=1.4)
fig.text(0.70, 0.435, "ESTA AVISA DE UN PROBLEMA, no de una señal.",
         fontsize=9.2, color=ROJO, fontweight="bold", va="top")

fig.text(0.035, 0.385, "LA DIFERENCIA, EN UNA FRASE CADA UNA", fontsize=11, color=NAVY,
         fontweight="bold", va="top")
fig.text(0.035, 0.342,
         "A.  ¿Esta variable dice algo sobre la salud de esta celda?  Se mide dentro de cada celda y "
         "sirve perfectamente. La pendiente dV/dt media da 0,96 en NMC\n"
         "     y el voltaje medio de descarga 0,92 en las dos químicas. El voltaje mínimo da 0,10 en "
         "LFP, y por eso es la primera candidata a salir.\n\n"
         "B.  ¿Estas dos variables dicen lo mismo entre sí?  Cuando la respuesta es que sí, como las "
         "dos pendientes con 0,98, no se puede repartir el mérito\n"
         "     entre ellas de forma confiable. El peso del grupo completo sí es confiable, el de cada "
         "una por separado no.",
         fontsize=10.1, color=TINTA, va="top", linespacing=1.5)

fig.text(0.035, 0.155, "Y LAS VARIABLES NO SE ELIGIERON POR CORRELACIÓN", fontsize=11,
         color=NAVY, fontweight="bold", va="top")
fig.text(0.035, 0.112,
         "Se eligieron con cuatro criterios declarados antes de medir nada. No reconstruir el "
         "objetivo, no ser el índice del tiempo, variar dentro de las fuentes que\n"
         "entrenan y estar disponible en la mayoría de ellas. La correlación se calculó DESPUÉS de "
         "fijar el conjunto, justamente para que no fuera un criterio\n"
         "de selección disfrazado. Si se hubieran elegido por correlación, el conjunto estaría "
         "sesgado hacia las variables que mejor se ven en estos datos.",
         fontsize=10, color=TINTA2, va="top", linespacing=1.5)

fig.savefig(SAL, facecolor="#ffffff")
print("escrito", SAL)
