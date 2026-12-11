# -*- coding: utf-8 -*-
"""Tres figuras para explicar que aporta la herramienta, pensadas para mostrar.

  Figura_negocio_1_que_hace.png     que entra, que sale y con que error
  Figura_negocio_2_cuanto_aporta.png  decidir a ciegas, por historial o con la herramienta
  Figura_negocio_3_dod.png          la receta de uso condicionado, 607 contra 10.078 ciclos

Todas las cifras salen de mediciones del proyecto, ninguna es supuesta.
Paleta de tres tonos validada para vision con deficiencia de color.

Para correrlo:
    python3 proyecto/figuras_negocio.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
FIG = f"{RAIZ}/informe/figuras"
os.makedirs(FIG, exist_ok=True)

AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
TINTA, TINTA2, SUAVE = "#0b0b0b", "#52514e", "#8d8c87"
plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#c9c8c4", "axes.labelcolor": TINTA2,
                     "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.titlecolor": TINTA,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "axes.grid": True, "grid.color": "#ececea", "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False})


# ===================================================== 1. que hace la herramienta
def fig_que_hace():
    fig, ax = plt.subplots(figsize=(13.5, 6.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")

    cajas = [
        (2, "1. Entra el lote", "Celdas retiradas de un equipo.\nNo se sabe cual sirve\ny cual no.", SUAVE),
        (26, "2. Una prueba corta", "Un ciclo de carga y descarga\npor celda, a condicion fija.\nNo hace falta su historia.", AZUL),
        (50, "3. Nueve variables", "Se miden de ese ciclo.\nNinguna usa la capacidad,\nque es lo que se quiere estimar.", AZUL),
        (74, "4. Sale la decision", "Estado de salud estimado\ny ventana de uso recomendada\npara el servicio que se busque.", AQUA),
    ]
    for x, tit, txt, col in cajas:
        ax.add_patch(FancyBboxPatch((x, 26), 22, 18, boxstyle="round,pad=0.6,rounding_size=1.2",
                                    facecolor="white", edgecolor=col, linewidth=2))
        ax.text(x + 11, 40.5, tit, ha="center", va="center", fontsize=11, color=col, weight="bold")
        ax.text(x + 11, 33, txt, ha="center", va="center", fontsize=9, color=TINTA2)
    for x in (24.5, 48.5, 72.5):
        ax.add_patch(FancyArrowPatch((x, 35), (x + 1.3, 35), arrowstyle="-|>", mutation_scale=18,
                                     color=SUAVE, linewidth=1.6))

    ax.text(2, 20.5, "Las nueve variables, todas de un solo ciclo", fontsize=10.5,
            color=TINTA, weight="bold")
    ax.text(2, 15.5,
            "De la descarga   voltaje medio, voltaje minimo,\n"
            "                 pendiente dV/dt media y maxima\n"
            "De la carga      duracion de la fase a voltaje constante,\n"
            "                 razon CV, carga entregada en esa fase\n"
            "Del ensayo       temperatura, tasa de carga",
            fontsize=9.5, color=TINTA2, va="top", family="monospace")

    ax.add_patch(FancyBboxPatch((64, 1.5), 34, 16, boxstyle="round,pad=0.6,rounding_size=1.2",
                                facecolor="#f3f7fd", edgecolor=AQUA, linewidth=1.5))
    ax.text(81, 14.2, "Con que precision, medido", ha="center", fontsize=10.5,
            color=TINTA, weight="bold")
    ax.text(81, 7.4,
            "NMC   0,82 puntos de salud\nLFP     1,80 puntos de salud\n\n"
            "Es decir, estimar 79,2 cuando era 80",
            ha="center", va="center", fontsize=10, color=TINTA2)

    ax.text(2, 52, "Que hace la herramienta", fontsize=15, color=TINTA, weight="bold")
    ax.text(2, 48, "Recibe una celda usada sin historia conocida y devuelve para que sirve. "
                   "Una prueba por celda, sin abrirla y sin destruirla.",
            fontsize=10.5, color=TINTA2)
    fig.tight_layout()
    fig.savefig(f"{FIG}/Figura_negocio_1_que_hace.png", dpi=170)
    plt.close(fig)
    print("  Figura_negocio_1_que_hace.png")


# ===================================================== 2. cuanto aporta
def fig_cuanto_aporta():
    d = pd.read_csv(f"{RAIZ}/salida_notebook/valor_negocio.csv")
    orden = ["A ciegas", "Por el historial", "Con la herramienta"]
    col = {"A ciegas": SUAVE, "Por el historial": NARANJA, "Con la herramienta": AZUL}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 6))

    # --- izquierda, celdas mal clasificadas ---
    x = np.arange(2); w = 0.26
    for k, c in enumerate(orden):
        v = [d[(d.quimica == q) & (d.criterio == c)]["mal_clasificadas_pct"].iloc[0]
             for q in ["NMC", "LFP"]]
        b = a1.bar(x + (k - 1) * w, v, width=w - 0.03, color=col[c], zorder=3, label=c)
        a1.bar_label(b, fmt="%.1f%%", fontsize=9.5, color=TINTA2, padding=2)
    a1.set_xticks(x, ["NMC", "LFP"], fontsize=11)
    a1.set_ylabel("celdas mal clasificadas (%)", fontsize=9.5)
    a1.set_ylim(0, 33)
    a1.grid(axis="x", visible=False)
    a1.set_title("Cuantas celdas se clasifican mal\n"
                 "promedio sobre todos los umbrales posibles entre 62 y 83 % de salud",
                 fontsize=10, loc="left")
    a1.legend(frameon=False, fontsize=9.5, loc="upper left")

    # --- derecha, los dos tipos de error ---
    y = np.arange(len(orden) * 2)
    etiq, acep, rech, colores = [], [], [], []
    for q in ["NMC", "LFP"]:
        for c in orden:
            r = d[(d.quimica == q) & (d.criterio == c)].iloc[0]
            etiq.append(f"{q}  -  {c}")
            acep.append(r["acepta_de_mas_pct"]); rech.append(r["rechaza_de_mas_pct"])
            colores.append(col[c])
    a2.barh(y, acep, color=NARANJA, height=0.62, zorder=3, label="acepta de mas, falla en servicio")
    a2.barh(y, rech, left=acep, color=AQUA, height=0.62, zorder=3,
            label="rechaza de mas, se pierde valor util")
    for i, (a, r) in enumerate(zip(acep, rech)):
        a2.text(a + r + 0.4, i, f"{a + r:.1f}%", va="center", fontsize=9, color=TINTA2)
    a2.set_yticks(y, etiq, fontsize=9.5)
    a2.invert_yaxis()
    a2.set_xlabel("celdas (%)", fontsize=9.5)
    a2.set_xlim(0, 32)
    a2.grid(axis="y", visible=False)
    a2.set_title("Los dos errores no cuestan lo mismo\n"
                 "uno deja fallar una celda instalada, el otro bota una celda que servia",
                 fontsize=10, loc="left")
    a2.legend(frameon=False, fontsize=9.5, loc="lower right")

    fig.suptitle("Cuanto aporta decidir con la herramienta en vez de decidir con el historial\n"
                 "medido sobre 74 celdas de prueba que el modelo nunca vio, 23.519 ciclos",
                 fontsize=12.5, x=0.008, ha="left", color=TINTA)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    fig.savefig(f"{FIG}/Figura_negocio_2_cuanto_aporta.png", dpi=170)
    plt.close(fig)
    print("  Figura_negocio_2_cuanto_aporta.png")


# ===================================================== 3. la receta del DoD
def fig_dod():
    # Sandia, celdas NMC identicas a 25 grados y 0,5C, solo cambia la ventana de ciclado
    v = [("Usarla completa\n0 a 100 %", 607), ("Ventana amplia\n20 a 80 %", 3459),
         ("Ventana estrecha\n40 a 60 %", 10078)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 5.6),
                                 gridspec_kw={"width_ratios": [1.35, 1]})
    y = np.arange(len(v))
    cols = [SUAVE, NARANJA, AQUA]
    b = a1.barh(y, [c for _, c in v], color=cols, height=0.58, zorder=3)
    for i, (_, c) in enumerate(v):
        a1.text(c + 180, i, f"{c:,}".replace(",", ".") + " ciclos", va="center",
                fontsize=11, color=TINTA, weight="bold")
    a1.annotate(f"{10078/607:.1f} veces mas ciclos", (10078, 2), xytext=(6200, 1.45),
                fontsize=10.5, color=AQUA, weight="bold")
    a1.set_yticks(y, [t for t, _ in v], fontsize=10.5)
    a1.invert_yaxis()
    a1.set_xlim(0, 13200)
    a1.set_xlabel("ciclos hasta el fin de vida", fontsize=9.5)
    a1.grid(axis="y", visible=False)
    a1.set_title("Celdas NMC identicas, mismo laboratorio, misma temperatura de 25 grados\n"
                 "y misma tasa de 0,5C. Lo unico distinto es la ventana en que se usan",
                 fontsize=10, loc="left")

    # energia total entregada, que es lo que de verdad compra el cliente
    ent = [607 * 1.0, 3459 * 0.6, 10078 * 0.2]
    b2 = a2.bar(np.arange(3), ent, color=cols, width=0.55, zorder=3)
    a2.bar_label(b2, fmt="%.0f", fontsize=10.5, color=TINTA, padding=3)
    a2.set_xticks(np.arange(3), ["0 a 100 %", "20 a 80 %", "40 a 60 %"], fontsize=10)
    a2.set_ylabel("cargas completas equivalentes entregadas", fontsize=9.5)
    a2.set_ylim(0, 2750)
    a2.annotate("", xy=(1, 2300), xytext=(2, 2300),
                arrowprops=dict(arrowstyle="<->", color=TINTA2, lw=1.2))
    a2.text(1.5, 2390, "practicamente lo mismo", ha="center", fontsize=9.5, color=TINTA2)
    a2.grid(axis="x", visible=False)
    a2.set_title("Y lo mismo contado en energia total entregada\n"
                 "ciclos por la fraccion de capacidad usada en cada uno",
                 fontsize=10, loc="left")

    fig.suptitle("La receta de uso condicionado, medida en celdas identicas de Sandia\n"
                 "La ventana estrecha da 16,6 veces mas ciclos, y en energia total entregada "
                 "empata con la ventana amplia. Para el negocio, 20 a 80 % es la recomendacion",
                 fontsize=12, x=0.008, ha="left", color=TINTA)
    fig.tight_layout(rect=[0, 0, 1, 0.86])
    fig.savefig(f"{FIG}/Figura_negocio_3_dod.png", dpi=170)
    plt.close(fig)
    print("  Figura_negocio_3_dod.png")


# ===================================================== 4. se puede integrar pouch
def fig_pouch():
    """Mide si el formato pouch se puede sumar al conjunto, con el control que
    hace falta para no culpar al pouch de un problema que es de todos."""
    fuera = [("LG-E71A\npouch 69,5 Ah", 12.38, 14.10, True),
             ("XJTU\n18650 2,0 Ah", 16.97, 3.86, False),
             ("UConn-ILCC\n18650 2,25 Ah", 9.92, 7.54, False),
             ("Tongji\n18650 3,5 Ah", 5.73, 4.01, False)]
    dentro = [("LG-E71A\npouch", 3.84, 1, True), ("UConn-ILCC\n18650", 1.54, 13, False),
              ("XJTU\n18650", 1.75, 8, False), ("Tongji\n18650", 0.64, 13, False)]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 6),
                                 gridspec_kw={"width_ratios": [1.25, 1]})
    y = np.arange(len(fuera)); w = 0.36
    a1.barh(y + w / 2, [f[1] for f in fuera], height=w - 0.04,
            color=[AQUA if f[3] else AZUL for f in fuera], zorder=3)
    a1.barh(y - w / 2, [f[2] for f in fuera], height=w - 0.04, color=SUAVE, zorder=3)
    for i, f in enumerate(fuera):
        a1.text(f[1] + 0.3, i + w / 2, f"{f[1]:.1f}", va="center", fontsize=9.5, color=TINTA2)
        a1.text(f[2] + 0.3, i - w / 2, f"{f[2]:.1f}", va="center", fontsize=9.5, color=TINTA2)
    a1.set_yticks(y, [f[0] for f in fuera], fontsize=9.5)
    a1.invert_yaxis()
    a1.set_xlabel("error en puntos de salud", fontsize=9.5)
    a1.set_xlim(0, 20)
    a1.grid(axis="y", visible=False)
    a1.legend(handles=[Line2D([], [], color=AQUA, lw=7, label="la fuente dejada fuera es pouch"),
                       Line2D([], [], color=AZUL, lw=7, label="la fuente dejada fuera es 18650"),
                       Line2D([], [], color=SUAVE, lw=7, label="decir el promedio")],
              frameon=False, fontsize=9, loc="lower right")
    a1.set_title("Si la fuente NO esta en el entrenamiento\n"
                 "el pouch no sale peor que un 18650 de otro laboratorio, sale mejor que dos de ellos",
                 fontsize=10, loc="left")

    x = np.arange(len(dentro))
    b = a2.bar(x, [d[1] for d in dentro], width=0.55, zorder=3,
               color=[AQUA if d[3] else AZUL for d in dentro])
    a2.bar_label(b, fmt="%.2f", fontsize=10, color=TINTA2, padding=3)
    for i, d_ in enumerate(dentro):
        a2.text(i, -0.33, f"{d_[2]} celda{'s' if d_[2] > 1 else ''}", ha="center",
                fontsize=8.5, color=SUAVE)
    a2.set_xticks(x, [d[0] for d in dentro], fontsize=9)
    a2.set_ylabel("error en puntos de salud", fontsize=9.5)
    a2.set_ylim(-0.6, 4.6)
    a2.grid(axis="x", visible=False)
    a2.set_title("Si la fuente SI esta en el entrenamiento\n"
                 "el pouch funciona, con mas error, y se midio sobre UNA sola celda",
                 fontsize=10, loc="left")

    fig.suptitle("Se puede integrar el formato pouch. La respuesta honesta es que si se puede sumar "
                 "y que no esta comprobado\n"
                 "Lo que falla al cambiar de laboratorio le pasa igual a los 18650, asi que el "
                 "problema no es el formato. Faltan celdas pouch",
                 fontsize=12, x=0.008, ha="left", color=TINTA)
    fig.tight_layout(rect=[0, 0, 1, 0.86])
    fig.savefig(f"{FIG}/Figura_negocio_4_pouch.png", dpi=170)
    plt.close(fig)
    print("  Figura_negocio_4_pouch.png")


if __name__ == "__main__":
    fig_que_hace()
    fig_cuanto_aporta()
    fig_dod()
    fig_pouch()
    print(f"\nlistas en {FIG}")
