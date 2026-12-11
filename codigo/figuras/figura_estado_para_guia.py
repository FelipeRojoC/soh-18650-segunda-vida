# -*- coding: utf-8 -*-
"""Figura para el profesor guia, que evalua metodo y no la fisica de la bateria.

No habla de quimica ni de celdas. Habla de que afirma el trabajo, con que
evidencia, que limites estan declarados y como llega a la entrega. Es lo que
un profesor guia de cualquier area puede evaluar y exigir.

Salida: informe/figuras/Figura_estado_para_guia.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
from matplotlib.lines import Line2D

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
FIG = f"{RAIZ}/informe/figuras"
os.makedirs(FIG, exist_ok=True)
AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
TINTA, TINTA2, SUAVE, PALIDO = "#0b0b0b", "#52514e", "#8d8c87", "#e8e7e4"
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white"})

# estado, 0 comprobado, 1 medido y declarado como limite, 2 pendiente
AFIRMA = [
 ("Se estima el estado de salud sin usar la variable que se quiere estimar", 0,
  "error de 0,8 y 1,8 puntos sobre 100"),
 ("El resultado no esta inflado por fuga de datos", 0,
  "particion por unidad completa, con verificacion automatica"),
 ("Se le gana con holgura a la practica actual de decidir con el historial", 0,
  "2,2 % de error contra 4,8 %"),
 ("Se le gana a una linea base trivial", 0,
  "5,4 veces mejor que predecir el promedio"),
 ("Se identifico y cuantifico una condicion donde el metodo NO funciona", 1,
  "falla en 4 de 7 pruebas de generalidad"),
 ("La causa de esa falla esta medida, no supuesta", 0,
  "medida en 364 unidades y 6 fuentes independientes"),
 ("Hay un protocolo escrito para resolverla, con criterio fijado de antemano", 2,
  "falta ejecutar un candidato de tres"),
 ("Se amplio el alcance a un segundo formato de unidad", 1,
  "se puede sumar, con 3 unidades no se comprueba"),
 ("La recomendacion de uso tiene respaldo numerico", 0,
  "607 contra 10.078 ciclos en unidades identicas"),
 ("Las zonas con poca evidencia estan identificadas y declaradas", 1,
  "3,5 % de los datos en los dos tramos bajos"),
]

HITOS = [("27 nov", "Reunion de hoy\ncorrecciones del avance", AZUL),
         ("30 nov", "Capitulo de resultados\nredactado", SUAVE),
         ("3 dic", "PRIMERA devolucion\ndel profesor guia", NARANJA),
         ("6 dic", "Correcciones aplicadas\ny limitaciones escritas", SUAVE),
         ("7 dic", "SEGUNDA devolucion\ndel profesor guia", NARANJA),
         ("9 dic", "ENTREGA\ndel informe final", AQUA)]

COL = {0: AQUA, 1: AZUL, 2: NARANJA}
NOM = {0: "comprobado con medicion", 1: "medido, y declarado como limite del alcance",
       2: "pendiente, con plan y fecha"}


def main():
    fig, ax = plt.subplots(figsize=(14, 9.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.set_autoscale_on(False)   # si no, cada patch vuelve a expandir los limites
    ax.text(1, 97.5, "Estado del trabajo y plan hasta la entrega",
            fontsize=18, color=TINTA, weight="bold", va="top")
    ax.text(1, 93,
            "Que afirma el trabajo, con que evidencia lo sostiene y que limites deja declarados. "
            "Cada afirmacion tiene un numero medido detras y un\nscript que la reproduce, "
            "ninguna es una apreciacion.",
            fontsize=11.5, color=TINTA2, va="top")

    ax.text(1, 85, "Las diez afirmaciones del trabajo", fontsize=13.5, color=TINTA, weight="bold")
    y0, dy = 80, 5.6
    for i, (txt, est, ev) in enumerate(AFIRMA):
        y = y0 - i * dy
        ax.add_patch(Rectangle((1, y - 1.6), 97, 4.5,
                               facecolor="#fbfbfa" if i % 2 == 0 else "white", edgecolor="none"))
        ax.add_patch(Circle((3.2, y + 0.6), 0.85, facecolor=COL[est], edgecolor="none"))
        ax.text(5.5, y + 1.55, txt, fontsize=11.2, color=TINTA, va="center")
        ax.text(5.5, y - 0.55, ev, fontsize=9.6, color=TINTA2, va="center", style="italic")

    leg = [Line2D([], [], marker="o", ls="", ms=11, color=COL[k], label=NOM[k]) for k in (0, 1, 2)]
    ax.legend(handles=leg, loc="upper right", bbox_to_anchor=(0.995, 0.925),
              frameon=False, fontsize=10.5, ncol=1)

    # --- linea de tiempo ---
    ax.text(1, 19.5, "Lo que queda hasta el 9 de diciembre",
            fontsize=13.5, color=TINTA, weight="bold")
    ax.add_patch(Rectangle((4, 11.4), 90, 0.5, facecolor=PALIDO, edgecolor="none"))
    xs = np.linspace(6, 92, len(HITOS))
    for x, (fecha, txt, col) in zip(xs, HITOS):
        ax.add_patch(Circle((x, 11.65), 1.25, facecolor=col, edgecolor="white", lw=2))
        ax.text(x, 14.6, fecha, ha="center", fontsize=11.5, color=TINTA, weight="bold")
        ax.text(x, 8.6, txt, ha="center", fontsize=9.6, color=TINTA2, va="top")

    ax.add_patch(FancyBboxPatch((1, 0.5), 97, 4.4,
                                boxstyle="round,pad=0.5,rounding_size=0.8",
                                facecolor="#fdf6f3", edgecolor=NARANJA, linewidth=1.5))
    ax.text(2.5, 3.6, "Lo que necesito de usted hoy, para que este plan se cumpla",
            fontsize=11.5, color=TINTA, va="center", weight="bold")
    ax.text(2.5, 1.6, "1. Las correcciones del informe de avance        "
                      "2. Compromiso de devolucion el 3 y el 7 de diciembre",
            fontsize=11, color=TINTA2, va="center")
    fig.tight_layout()
    fig.savefig(f"{FIG}/Figura_estado_para_guia.png", dpi=165)
    plt.close(fig)
    print("  Figura_estado_para_guia.png")


if __name__ == "__main__":
    main()
