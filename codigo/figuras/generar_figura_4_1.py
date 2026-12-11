"""Figura 4.1: pipeline ETL, tareas con verbo en infinitivo y flechas planas; la última caja (dataset) lleva detalle y color distinto."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

OUT = Path(__file__).resolve().parent / "figuras" / "Figura_4_1_pipeline_ETL.png"
NAVY, INK, GRIS, VERDE, VERDEBG = "#1B2A41", "#222222", "#8A94A3", "#2E7D5B", "#E7F1EB"
plt.rcParams.update({"font.family": "Times New Roman", "text.color": INK})

fig, ax = plt.subplots(figsize=(11.6, 4.0)); ax.set_xlim(-0.1, 11.7); ax.set_ylim(0, 4.0); ax.axis("off")
w, h, gap = 2.45, 1.05, 0.6
x0 = (11.6 - (4 * w + 3 * gap)) / 2
fila1 = ["Seleccionar\nfuentes públicas", "Leer los datos\nde cada fuente", "Unificar el\nesquema de datos", "Calcular las\nvariables por ciclo"]
fila2 = ["Calcular\nel SoH", "Limpiar\nel SoH", "Definir ventana\ny tramos", "Generar los datasets\nunificados"]
y1, y2 = 2.75, 0.55

def caja(x, y, t, ult=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h if not ult else 1.7, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=VERDEBG if ult else "white", ec=VERDE if ult else NAVY, lw=1.4))
    if ult:
        ax.text(x + w / 2, y + 1.3, t, ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY, linespacing=1.15)
        ax.text(x + w / 2, y + 0.45, "un CSV por celda con una fila\npor ciclo, reunidos en dos\nconjuntos, NMC y LFP", ha="center", va="center", fontsize=10.5, color=INK, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY, linespacing=1.15)

def flecha(p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=13, color=GRIS, lw=1.5, shrinkA=0, shrinkB=0))

for i, t in enumerate(fila1): caja(x0 + i * (w + gap), y1, t)
for i, t in enumerate(fila2): caja(x0 + i * (w + gap), y2 - (0.3 if i == 3 else 0), t, ult=(i == 3))
for i in range(3):
    flecha((x0 + i * (w + gap) + w + 0.06, y1 + h / 2), (x0 + (i + 1) * (w + gap) - 0.06, y1 + h / 2))
    flecha((x0 + i * (w + gap) + w + 0.06, y2 + h / 2), (x0 + (i + 1) * (w + gap) - 0.06, y2 + h / 2))
# conexión de la caja 4 a la caja 5 (codo)
xa = x0 + 3 * (w + gap) + w / 2; xb = x0 + w / 2; ym = (y1 + y2 + h) / 2
ax.plot([xa, xa], [y1 - 0.02, ym], color=GRIS, lw=1.5, solid_capstyle="butt")
ax.plot([xa, xb], [ym, ym], color=GRIS, lw=1.5, solid_capstyle="butt")
flecha((xb, ym + 0.001), (xb, y2 + h + 0.04))
fig.savefig(OUT, dpi=250, bbox_inches="tight", facecolor="white"); print(OUT)
