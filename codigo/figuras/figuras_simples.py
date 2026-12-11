# -*- coding: utf-8 -*-
"""Figuras para alguien que no sabe nada del tema.

Sin jerga, sin siglas sin explicar y sin ejes raros. Cada cuadradito es una
celda, cada barra se lee sola y cada titulo dice la conclusion en una frase.

  Figura_simple_1_errores.png     de cada 100 celdas, en cuantas se equivoca
  Figura_simple_2_como_usarla.png  cuanto dura segun como se use
  Figura_simple_3_resumen.png      la pagina completa, lo que sirve y lo que falta

Para correrlo:
    python3 proyecto/figuras_simples.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
FIG = f"{RAIZ}/informe/figuras"
os.makedirs(FIG, exist_ok=True)

AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
TINTA, TINTA2, SUAVE, PALIDO = "#0b0b0b", "#52514e", "#8d8c87", "#dfdedb"
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white"})


def waffle(ax, malas, titulo, sub):
    """100 cuadraditos. Cada uno es una celda. Los naranjos son los errores."""
    for i in range(100):
        f, c = divmod(i, 10)
        col = NARANJA if i < malas else PALIDO
        ax.add_patch(Rectangle((c, 9 - f), 0.86, 0.86, facecolor=col, edgecolor="none"))
    ax.set_xlim(-0.3, 10.3); ax.set_ylim(-2.9, 12.6); ax.axis("off")
    ax.text(0, 11.9, titulo, fontsize=12, color=TINTA, weight="bold", va="top")
    ax.text(0, 10.75, sub, fontsize=9.5, color=TINTA2, va="top")
    ax.text(5, -1.9, f"{malas} de cada 100", ha="center", fontsize=15,
            color=NARANJA if malas > 6 else AQUA, weight="bold")


# ===================================================== 1. los errores
def fig_errores():
    datos = [("NMC", [("Sin medir nada\nse trata a todas igual", 17),
                      ("Con la ficha del equipo\nanos de uso y temperatura", 5),
                      ("Midiendo cada celda\ncon la herramienta", 2)]),
             ("LFP", [("Sin medir nada\nse trata a todas igual", 28),
                      ("Con la ficha del equipo\nanos de uso y temperatura", 13),
                      ("Midiendo cada celda\ncon la herramienta", 6)])]
    fig, axes = plt.subplots(2, 3, figsize=(13, 10))
    for fila, (quim, trio) in enumerate(datos):
        for col, (nom, mal) in enumerate(trio):
            waffle(axes[fila][col], mal, nom.split("\n")[0], nom.split("\n")[1])
        axes[fila][0].text(-1.6, 5, f"Celdas\n{quim}", fontsize=13, color=TINTA,
                           weight="bold", ha="center", va="center", rotation=90)
    fig.suptitle("De cada 100 celdas usadas, ¿en cuantas nos equivocamos al decidir si sirve?\n"
                 "Cada cuadradito es una celda. Los naranjos son las que quedaron mal clasificadas",
                 fontsize=14.5, x=0.015, ha="left", color=TINTA)
    fig.text(0.015, 0.025,
             "Equivocarse tiene dos costos. Si decimos que sirve y no servia, falla instalada. "
             "Si decimos que no sirve y si servia, botamos algo util.\n"
             "Medido sobre 74 celdas que el programa nunca habia visto.",
             fontsize=10, color=TINTA2)
    fig.tight_layout(rect=[0.02, 0.06, 1, 0.9])
    fig.savefig(f"{FIG}/Figura_simple_1_errores.png", dpi=165)
    plt.close(fig)
    print("  Figura_simple_1_errores.png")


# ===================================================== 2. como usarla
def fig_como_usarla():
    fig, ax = plt.subplots(figsize=(13.5, 8.6))
    ax.set_xlim(0, 108); ax.set_ylim(0, 80); ax.axis("off")
    ax.text(1, 77, "La misma celda dura muy distinto segun como se use",
            fontsize=16, color=TINTA, weight="bold", va="top")
    ax.text(1, 72.5, "Son celdas identicas, del mismo laboratorio y a la misma temperatura. "
                     "Lo unico distinto es cuanto se vacian y se llenan en cada uso.",
            fontsize=11.5, color=TINTA2, va="top")

    casos = [("Se usa entera", "se vacia del todo y se llena del todo", 607, SUAVE, 0, 100, False),
             ("Se usa con cuidado", "nunca baja del 20 % ni sube del 80 %", 3459, AQUA, 20, 80, True),
             ("Se usa muy poco", "solo entre el 40 % y el 60 %", 10078, NARANJA, 40, 60, False)]
    for i, (tit, sub, ciclos, col, lo, hi, reco) in enumerate(casos):
        y = 53 - i * 16
        ax.add_patch(FancyBboxPatch((2, y), 13, 8.5, boxstyle="round,pad=0.2,rounding_size=0.8",
                                    facecolor="white", edgecolor=SUAVE, linewidth=1.6))
        ax.add_patch(Rectangle((2 + 13 * lo / 100, y + 0.4), 13 * (hi - lo) / 100, 7.7,
                               facecolor=col, alpha=0.9, edgecolor="none"))
        ax.text(8.5, y - 2.4, f"usa del {lo} al {hi} %", ha="center", fontsize=9.5, color=TINTA2)
        ax.text(19, y + 6.2, tit, fontsize=13, color=TINTA, weight="bold", va="center")
        ax.text(19, y + 2.3, sub, fontsize=10, color=TINTA2, va="center")
        ancho = 50 * ciclos / 10078
        ax.add_patch(Rectangle((45, y + 1.8), ancho, 5.2, facecolor=col, edgecolor="none"))
        ax.text(45 + ancho + 1.3, y + 4.4, f"{ciclos:,}".replace(",", ".") + " usos",
                va="center", fontsize=13.5, color=TINTA, weight="bold")
        if reco:
            ax.text(19, y - 2.4, "ESTA ES LA RECOMENDACION", fontsize=10.5, color=AQUA,
                    weight="bold")

    ax.text(1, 11.5, "Lo importante, y no es lo que uno pensaria",
            fontsize=13, color=TINTA, weight="bold")
    ax.text(1, 7.8,
            "Usarla muy poco la hace durar 16 veces mas, pero en cada uso entrega muy poca energia. "
            "Sumando la energia de toda su vida, la opcion\n"
            "del medio entrega lo mismo que la de abajo y hay que cambiar el equipo cinco veces menos.",
            fontsize=11.5, color=TINTA2, va="top")
    fig.tight_layout()
    fig.savefig(f"{FIG}/Figura_simple_2_como_usarla.png", dpi=165)
    plt.close(fig)
    print("  Figura_simple_2_como_usarla.png")


# ===================================================== 3. la pagina resumen
def fig_resumen():
    fig, ax = plt.subplots(figsize=(13.5, 9))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.text(1, 97, "El trabajo en una pagina", fontsize=18, color=TINTA, weight="bold", va="top")
    ax.text(1, 92.3, "Celdas de bateria que ya se retiraron de un equipo. La pregunta es cuales "
                     "todavia sirven para otra cosa y como habria que usarlas.",
            fontsize=11.5, color=TINTA2, va="top")

    bloques = [
        (1, 62, 31, 25, AZUL, "Que hace",
         "Le hace una prueba corta a cada\ncelda, de una carga y una\ndescarga, y dice que tan sana\nesta.\n\n"
         "No hay que abrirla, ni romperla,\nni saber de donde viene."),
        (34.5, 62, 31, 25, AQUA, "Que tan bien lo hace",
         "Se equivoca en menos de\n1 punto de 100 al estimar la\nsalud de la celda.\n\n"
         "Decidiendo con la ficha del\nequipo se equivoca el doble.\nSin medir nada, siete veces mas."),
        (68, 62, 31, 25, NARANJA, "El segundo hallazgo",
         "No solo dice si sirve, dice\ncomo usarla.\n\n"
         "Usandola entre el 20 y el 80 %\nen vez de a fondo, la misma\ncelda dura casi 6 veces mas."),
    ]
    for x, y, w, h, col, tit, txt in bloques:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.7,rounding_size=1.2",
                                    facecolor="white", edgecolor=col, linewidth=2.2))
        ax.text(x + w / 2, y + h - 3.2, tit, ha="center", fontsize=13.5, color=col, weight="bold")
        ax.text(x + 2, y + h - 7, txt, fontsize=10.3, color=TINTA2, va="top")

    ax.add_patch(FancyBboxPatch((1, 30), 64, 26, boxstyle="round,pad=0.7,rounding_size=1.2",
                                facecolor="#fbfbfa", edgecolor=SUAVE, linewidth=1.4))
    ax.text(3, 52.5, "Con cuanto se trabajo", fontsize=13, color=TINTA, weight="bold")
    filas = [("Laboratorios de donde salen los datos", "9, de 5 paises"),
             ("Celdas con historia completa de envejecimiento", "668"),
             ("Celdas que sirven para ensenarle al programa", "364"),
             ("Mediciones de un ciclo completo usadas", "103.479"),
             ("Tamanos de celda cubiertos", "de 25 mAh a 69,5 Ah")]
    for i, (a, b) in enumerate(filas):
        ax.text(3.5, 47.5 - i * 3.6, a, fontsize=10.6, color=TINTA2)
        ax.text(62, 47.5 - i * 3.6, b, fontsize=10.6, color=TINTA, weight="bold", ha="right")

    ax.add_patch(FancyBboxPatch((68, 30), 31, 26, boxstyle="round,pad=0.7,rounding_size=1.2",
                                facecolor="#fdf6f3", edgecolor=NARANJA, linewidth=1.6))
    ax.text(83.5, 52.5, "Lo que todavia no se puede", ha="center", fontsize=12.5,
            color=NARANJA, weight="bold")
    ax.text(70, 48.5,
            "Si llega una celda de un origen\ndel que no tenemos ni una sola\n"
            "celda de referencia, el programa\nfalla.\n\n"
            "Ya sabemos por que pasa y hay\nun plan escrito para resolverlo.",
            fontsize=10.3, color=TINTA2, va="top")

    ax.text(1, 25, "Por que falla con un origen nuevo, en una frase",
            fontsize=13, color=TINTA, weight="bold")
    ax.text(1, 20.8,
            "Las senales que mira el programa funcionan casi perfecto dentro de una misma celda, "
            "y cambian de nivel de un laboratorio a otro.\n"
            "Es como medir la fiebre con termometros mal calibrados. Cada uno sirve para seguir a "
            "su paciente y no sirve para comparar entre pacientes.",
            fontsize=11.2, color=TINTA2, va="top")

    ax.text(1, 11, "Lo que sigue", fontsize=13, color=TINTA, weight="bold")
    pasos = ["Probar la forma de calibrar que queda pendiente. Es lo que podria resolver el problema de arriba.",
             "Conseguir mas celdas de formato plano. Hoy hay solo 3 y hacen falta para poder afirmar algo.",
             "Preguntar al laboratorio si puede hacerle una prueba de entrada a cada celda que recibe."]
    for i, p in enumerate(pasos):
        ax.text(1.5, 7 - i * 3.1, f"{i+1}.", fontsize=11, color=AZUL, weight="bold")
        ax.text(4.2, 7 - i * 3.1, p, fontsize=11, color=TINTA2)
    fig.tight_layout()
    fig.savefig(f"{FIG}/Figura_simple_3_resumen.png", dpi=165)
    plt.close(fig)
    print("  Figura_simple_3_resumen.png")


if __name__ == "__main__":
    fig_errores()
    fig_como_usarla()
    fig_resumen()
    print(f"\nlistas en {FIG}")
