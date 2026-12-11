# -*- coding: utf-8 -*-
"""Figuras del informe final. Tipografia Times New Roman para que calcen con el Doc.
Salida en Entregables/09_Figuras_Informe/. Fuente de datos, Entregables/08_Con_ISU/tablas/."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
TAB  = os.path.join(RAIZ, "Entregables", "08_Con_ISU", "tablas")
OUT  = os.path.join(RAIZ, "Entregables", "09_Figuras_Informe")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.labelsize": 10.5,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#d9d9d9",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "legend.frameon": False,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# Sistema de color del informe
#   Reservados, no se usan para otra cosa
NMC_C, LFP_C = "#2a78d6", "#eb6834"      # azul = NMC, naranja = LFP, siempre
#   Series que no son quimica, una sola familia para no hacer arcoiris
GRIS      = "#8a8a8a"                     # referencia o linea base
AQUA      = "#1baf7a"                     # serie secundaria principal
AQUA_OSC  = "#0f7a55"                     # variante oscura
AQUA_CLA  = "#8ad9bd"                     # variante clara
AZUL, NARANJA, VERDE = NMC_C, LFP_C, AQUA

def guardar(fig, nombre):
    ruta = os.path.join(OUT, nombre)
    fig.savefig(ruta)
    plt.close(fig)
    print("  " + nombre)

def acento(s):
    """Ampere-Lyon se escribe con tilde en todo el informe."""
    return s.replace("Ampere-Lyon", "Ampère-Lyon")

def leer(n):
    return pd.read_csv(os.path.join(TAB, n))

# ---------------------------------------------------------------- Figura 5.1
# Error de los modelos por quimica, validacion cruzada agrupada, 15 mediciones
d = leer("02_validacion_cruzada.csv")
d = d[(d.conjunto == "con ISU") & (d.modelo != "Regresion lineal")]
orden = ["Linea base", "Random Forest", "XGBoost"]
etq = ["Línea base\n(media del tramo)", "Random Forest", "XGBoost"]
fig, ax = plt.subplots(figsize=(6.3, 3.4))
x = np.arange(len(orden)); w = 0.36
for i, (q, c) in enumerate([("NMC", AZUL), ("LFP", NARANJA)]):
    s = d[d.quimica == q].set_index("modelo").reindex(orden)
    ax.bar(x + (i - 0.5) * w, s.media, w, yerr=s.desv, capsize=3,
           color=c, edgecolor="white", linewidth=0.6, label=q,
           error_kw={"elinewidth": 0.9, "ecolor": "#555555"})
    for xi, v in zip(x + (i - 0.5) * w, s.media):
        ax.text(xi, v + 0.18, ("%.2f" % v).replace(".", ","), ha="center",
                va="bottom", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(etq)
ax.set_ylabel("RMSE, puntos de SoH")
ax.set_title("Error de estimación del SoH en celda nueva del mismo laboratorio")
ax.legend(loc="upper right")
ax.set_ylim(0, 8.2)
ax.text(0.005, -0.30, "Validación cruzada agrupada por celda, 5 pliegues y 3 repeticiones, 15 mediciones. "
        "La barra de error es una desviación estándar.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_1_error_por_modelo.png")

# ---------------------------------------------------------------- Figura 5.2
# Error por fuente y formato
d = leer("08_error_celda_nueva_por_fuente.csv")
d = d[~d.fuente.str.startswith("TODO")].copy()
corto = {"18650": "18650", "pouch laboratorio": "pouch lab.", "pouch automotriz": "pouch autom."}
d["lab"] = d.quimica + "\n" + d.fuente.map(acento) + "\n" + d.formato.map(corto)
d["orden"] = (d.quimica == "LFP").astype(int)
d = d.sort_values(["orden", "rmse"])
fig, ax = plt.subplots(figsize=(7.0, 3.6))
col = [NMC_C if q == "NMC" else LFP_C for q in d.quimica]
tra = ["" if f == "18650" else "//" for f in d.formato]
for i, (v, c, t) in enumerate(zip(d.rmse, col, tra)):
    ax.bar(i, v, color=c, edgecolor="white", linewidth=0.8, hatch=t)
for i, (v, p) in enumerate(zip(d.rmse, d.p90_error_abs)):
    ax.text(i, v + 0.12, ("%.2f" % v).replace(".", ","), ha="center", va="bottom", fontsize=9)
ax.set_xticks(range(len(d)))
ax.set_xticklabels(d.lab, fontsize=7.6)
ax.set_ylabel("RMSE, puntos de SoH")
ax.set_title("Error por laboratorio y por formato de celda")
h = [plt.Rectangle((0, 0), 1, 1, color=NMC_C), plt.Rectangle((0, 0), 1, 1, color=LFP_C),
     plt.Rectangle((0, 0), 1, 1, fc="white", ec="#444444", hatch="//")]
ax.legend(h, ["NMC", "LFP", "Formato pouch"], loc="upper left", ncol=3)
ax.set_ylim(0, 8.6)
ax.text(0.005, -0.40, "Las cinco primeras columnas son NMC y las tres últimas LFP. El formato pouch "
        "multiplica el error por cuatro respecto de la celda cilíndrica.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_2_error_por_fuente_y_formato.png")

# ---------------------------------------------------------------- Figura 5.3
# Importancia por permutacion, por tramo, las dos quimicas
d = leer("04_importancia.csv")
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.9))
for ax, q in zip(axes, ["NMC", "LFP"]):
    cq = NMC_C if q == "NMC" else LFP_C
    alto = d[(d.quimica == q) & (d.tramo == "alto 85-70")].sort_values("media")
    bajo = d[(d.quimica == q) & (d.tramo == "bajo 70-60")].set_index("variable")
    y = np.arange(len(alto)); h = 0.38
    ax.barh(y + h/2, alto.media, h, color=cq, edgecolor="white",
            linewidth=0.5, label="Tramo alto, 85 a 70")
    ax.barh(y - h/2, bajo.reindex(alto.variable).media.values, h, color=cq, alpha=0.45,
            edgecolor="white", linewidth=0.5, label="Tramo bajo, 70 a 60")
    ax.set_yticks(y); ax.set_yticklabels(alto.variable, fontsize=8.8)
    ax.set_xlabel("Aumento del RMSE al permutar")
    ax.set_title(q + ", " + str(len(alto)) + " variables")
h = [plt.Rectangle((0,0),1,1, fc="#555555"), plt.Rectangle((0,0),1,1, fc="#555555", alpha=0.45)]
fig.legend(h, ["Tramo alto, 85 a 70", "Tramo bajo, 70 a 60"],
           loc="upper center", bbox_to_anchor=(0.5, 0.94), ncol=2, fontsize=9)
fig.suptitle("Importancia por permutación, comparada entre los dos tramos", y=1.03)
fig.text(0.01, -0.06, "El orden se mantiene al cruzar el 70% de SoH, con correlación de orden de +0,80 en NMC "
         "y +0,93 en LFP, lo que indica un solo régimen dentro de la ventana.",
         fontsize=8.5, color="#555555")
fig.tight_layout()
guardar(fig, "Figura_5_4_importancia_por_tramo.png")

# ---------------------------------------------------------------- Figura 5.4
# Importancia por grupos de variables colineales
d = leer("12_importancia_por_grupos.csv")
d = d[d.tramo == "toda la ventana"]
# NMC traía el nombre del bloque en singular, así que al cruzarlo con los de LFP
# quedaba vacío y sus barras no se dibujaban
d["grupo"] = d.grupo.replace({"voltaje de descarga": "voltajes de descarga",
                              "condición de ensayo": "condiciones de ensayo"})
fig, ax = plt.subplots(figsize=(6.3, 3.2))
grupos = list(d[d.quimica == "LFP"].sort_values("media", ascending=False).grupo)
x = np.arange(len(grupos)); w = 0.36
for i, (q, c) in enumerate([("NMC", AZUL), ("LFP", NARANJA)]):
    s = d[d.quimica == q].set_index("grupo").reindex(grupos)
    v = s.media.fillna(0).values
    ax.bar(x + (i - 0.5) * w, v, w, color=c, edgecolor="white", linewidth=0.6, label=q,
           yerr=[v - s.ic_bajo.fillna(0).values, s.ic_alto.fillna(0).values - v],
           capsize=3, error_kw={"elinewidth": 0.9, "ecolor": "#555555"})
ax.set_xticks(x)
ax.set_xticklabels([g.replace(" de ", " de\n") for g in grupos], fontsize=8.8)
ax.set_ylabel("Aumento del RMSE al permutar el grupo")
ax.set_title("Importancia agrupada por bloques de variables correlacionadas")
ax.legend()
ax.text(0.005, -0.32, "Se permuta el bloque completo para evitar el sesgo que la permutación individual "
        "introduce cuando las variables están correlacionadas (Hooker, Mentch & Zhou, 2021).",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_5_importancia_por_grupos.png")

# ---------------------------------------------------------------- Figura 5.5
# Transferencia a un laboratorio no visto
d = leer("03_dejar_fuente_fuera.csv")
d = d.sort_values(["quimica", "rmse"])
fig, ax = plt.subplots(figsize=(6.8, 3.6))
x = np.arange(len(d)); w = 0.38
colm = [NMC_C if q == "NMC" else LFP_C for q in d.quimica]
ax.bar(x - w/2, d.rmse, w, color=colm, edgecolor="white", linewidth=0.6)
ax.bar(x + w/2, d.rmse_base, w, color=GRIS, edgecolor="white", linewidth=0.6)
h = [plt.Rectangle((0,0),1,1, fc=NMC_C), plt.Rectangle((0,0),1,1, fc=LFP_C),
     plt.Rectangle((0,0),1,1, fc=GRIS)]
ax.legend(h, ["Modelo, NMC", "Modelo, LFP", "Línea base, media del tramo"],
          loc="upper left", fontsize=9)
for i, g in enumerate(d.le_gana):
    if g:
        ax.text(i, max(d.rmse.iloc[i], d.rmse_base.iloc[i]) + 0.3, "gana",
                ha="center", fontsize=9, color=VERDE)
ax.set_xticks(x)
ax.set_xticklabels([acento(f) + "\n" + q for f, q in zip(d.fuente_fuera, d.quimica)], fontsize=8.5)
ax.set_ylabel("RMSE, puntos de SoH")
ax.set_title("Validación dejando un laboratorio completo fuera del entrenamiento")
ax.text(0.005, -0.34, "El modelo supera a la línea base en 2 de 8 casos. La estimación no transfiere a un "
        "laboratorio no visto, y esa es la limitación principal del trabajo.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_6_dejar_laboratorio_fuera.png")

# ---------------------------------------------------------------- Figura 5.6
# Aporte de ISU por tramo
d = leer("06_aporte_de_isu_por_tramo.csv")
fig, ax = plt.subplots(figsize=(5.6, 3.2))
tramos = ["alto 85-70", "bajo 70-60"]
x = np.arange(2); w = 0.36
for i, (c, col) in enumerate([("sin ISU", GRIS), ("con ISU", AQUA)]):
    s = d[d.conjunto == c].set_index("tramo").reindex(tramos)
    ax.bar(x + (i - 0.5) * w, s.rmse, w, color=col, edgecolor="white",
           linewidth=0.6, label=c)
    for xi, v in zip(x + (i - 0.5) * w, s.rmse):
        ax.text(xi, v + 0.12, ("%.2f" % v).replace(".", ","), ha="center",
                va="bottom", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(["Tramo alto\n85 a 70", "Tramo bajo\n70 a 60"])
ax.set_ylabel("RMSE, puntos de SoH")
ax.set_title("Aporte de ISU-ILCC, evaluado sobre las mismas celdas")
ax.legend(); ax.set_ylim(0, 9)
ax.text(0.005, -0.32, "En los dos casos se evalúa sobre las celdas que no son de ISU, de modo que lo único "
        "que cambia es si ISU estuvo en el entrenamiento. En el tramo bajo el error cae un 10%.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_3_aporte_de_isu.png")

# ---------------------------------------------------------------- Figura 5.7
# Caso de negocio
d = leer("07_valor_negocio.csv")
met = ["A ciegas", "Por el historial", "Con la herramienta"]
etq = ["A ciegas,\nsin medir", "Por el historial\nde la ficha", "Con la\nherramienta"]
fig, ax = plt.subplots(figsize=(6.0, 3.3))
x = np.arange(3); w = 0.36
for i, (q, c) in enumerate([("NMC", AZUL), ("LFP", NARANJA)]):
    s = d[d.quimica == q].set_index("metodo").reindex(met)
    ax.bar(x + (i - 0.5) * w, s.mal_clasificadas_pct, w, color=c,
           edgecolor="white", linewidth=0.6, label=q)
    for xi, v in zip(x + (i - 0.5) * w, s.mal_clasificadas_pct):
        ax.text(xi, v + 0.5, ("%.1f" % v).replace(".", ",") + "%", ha="center",
                va="bottom", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(etq)
ax.set_ylabel("Celdas mal clasificadas, %")
ax.set_title("Celdas mal clasificadas según cómo se decide el destino")
ax.legend(); ax.set_ylim(0, 31)
ax.text(0.005, -0.32, "Promedio de todos los umbrales de interés entre 62,5% y 83% de SoH, con validación "
        "cruzada agrupada por celda y quince mediciones.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_8_caso_de_negocio.png")

# ---------------------------------------------------------------- Figura 5.8
# Los dos tipos de error, que no cuestan lo mismo
fig, ax = plt.subplots(figsize=(5.8, 3.2))
x = np.arange(3); w = 0.36
for i, (q, c) in enumerate([("NMC", AZUL), ("LFP", NARANJA)]):
    s = d[d.quimica == q].set_index("metodo").reindex(met)
    ax.bar(x + (i - 0.5) * w, s.acepta_de_mas_pct, w, color=c,
           edgecolor="white", linewidth=0.6, label=q + ", acepta de más")
    ax.bar(x + (i - 0.5) * w, s.rechaza_de_mas_pct, w, bottom=s.acepta_de_mas_pct,
           color=c, alpha=0.42, edgecolor="white", linewidth=0.6,
           label=q + ", rechaza de más")
ax.set_xticks(x); ax.set_xticklabels(etq)
ax.set_ylabel("Celdas mal clasificadas, %")
ax.set_title("Los dos tipos de error no cuestan lo mismo")
ax.legend(fontsize=8.5, ncol=2)
ax.set_ylim(0, 34)
ax.text(0.005, -0.32, "El laboratorio indicó que aceptar una celda mala cuesta más que rechazar una buena, "
        "por lo que el umbral verde de NMC se eleva hasta exigir 99% de confianza.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_9_tipos_de_error.png")

# ---------------------------------------------------------------- Figura 5.9
# Cuantas celdas hacen falta para recalibrar
d = leer("09_cuantas_celdas_hacen_falta.csv")
fig, ax = plt.subplots(figsize=(5.8, 3.3))
estilos = ["-", "--", "-.", ":"]
usados = {"NMC": 0, "LFP": 0}
for f, g in d.groupby("fuente", sort=False):
    g = g.sort_values("celdas")
    q = g.quimica.iloc[0]
    c = NMC_C if q == "NMC" else LFP_C
    ls = estilos[usados[q] % len(estilos)]; usados[q] += 1
    ax.plot(g.celdas, g.rmse, marker="o", ms=4, lw=1.5, color=c, ls=ls,
            label=acento(f) + ", " + q)
    ax.fill_between(g.celdas, g.rmse - g.desv, g.rmse + g.desv, color=c, alpha=0.10)
ax.set_xlabel("Celdas propias usadas para recalibrar")
ax.set_ylabel("RMSE, puntos de SoH")
ax.set_title("Cuántas celdas propias hacen falta para recalibrar el modelo")
ax.legend(fontsize=8.5)
ax.text(0.005, -0.32, "El error se estabiliza alrededor de las veinte celdas propias, lo que fija el tamaño "
        "mínimo del lote de recalibración del laboratorio.",
        transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
guardar(fig, "Figura_5_7_celdas_para_recalibrar.png")

# ---------------------------------------------------------------- Figura 6.1
# Semaforo por quimica
fig, axes = plt.subplots(2, 1, figsize=(6.6, 4.2), sharex=True)
cfg = [("NMC", 72.0, 64.5, NMC_C), ("LFP", 73.0, 65.5, LFP_C)]
for ax, (q, verde, gris_lo, c) in zip(axes, cfg):
    ax.axhspan(0, 1, xmin=0, xmax=1, color="white")
    ax.barh(0, 85 - verde, left=verde, height=0.5, color=AQUA, alpha=0.9)
    ax.barh(0, verde - gris_lo, left=gris_lo, height=0.5, color="#c9c9c9")
    ax.barh(0, gris_lo - 60, left=60, height=0.5, color="#d64a4a", alpha=0.85)
    ax.text((verde + 85) / 2, 0, "Segunda vida", ha="center", va="center",
            fontsize=10, color="white")
    ax.text((gris_lo + verde) / 2, 0, "Uso condicionado", ha="center", va="center", fontsize=9)
    ax.text((60 + gris_lo) / 2, 0, "Reciclaje", ha="center", va="center",
            fontsize=10, color="white")
    for v in (gris_lo, verde):
        ax.axvline(v, color="#333333", lw=0.9, ls=(0, (4, 3)))
        ax.text(v, 0.42, ("%.1f" % v).replace(".", ",") + "%", ha="center",
                fontsize=9, color="#333333")
    ax.set_yticks([]); ax.set_ylim(-0.5, 0.65); ax.set_xlim(60, 85)
    ax.grid(False)
    ax.set_ylabel(q, rotation=0, ha="right", va="center", fontsize=12, color=c)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
axes[1].set_xlabel("SoH estimado por la herramienta, %")
axes[0].set_title("Regla de decisión por química, con el umbral de interés en 70% de SoH")
fig.text(0.01, -0.02, "El verde exige que la celda esté sobre 70% con 99% de confianza. En NMC queda en 72,0% "
         "y cubre el 96,9% de los casos. En LFP queda en 73,0%.\nLa franja gris es la zona donde el error de "
         "la herramienta no permite decidir y la celda pasa a una medición adicional.",
         fontsize=8.5, color="#555555")
fig.tight_layout()
guardar(fig, "Figura_7_2_semaforo_por_quimica.png")

# ---------------------------------------------------------------- Figura 6.2
# DoD y vida util
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 3.3))
vent = ["Completa\n0 a 100%", "Amplia\n20 a 80%", "Estrecha\n40 a 60%"]
cic = [607, 3459, 10078]
ene = [None, 2075, 2016]
a1.bar(range(3), cic, color=[GRIS, AQUA, AQUA_OSC], edgecolor="white", linewidth=0.6)
for i, v in enumerate(cic):
    a1.text(i, v + 150, format(v, ",d").replace(",", "."), ha="center", fontsize=9)
a1.set_xticks(range(3)); a1.set_xticklabels(vent, fontsize=9)
a1.set_ylabel("Ciclos hasta 80% de SoH")
a1.set_title("Ciclos según la ventana de uso")
a1.set_ylim(0, 11800)
a2.bar([1, 2], [2075, 2016], color=[AQUA, AQUA_OSC], edgecolor="white", linewidth=0.6)
for i, v in zip([1, 2], [2075, 2016]):
    a2.text(i, v + 40, format(v, ",d").replace(",", "."), ha="center", fontsize=9)
a2.set_xticks(range(3)); a2.set_xticklabels(vent, fontsize=9)
a2.set_ylabel("Cargas completas equivalentes")
a2.set_title("La misma energía total entregada")
a2.set_ylim(0, 2500)
fig.suptitle("Efecto de la profundidad de descarga sobre la vida útil, celdas idénticas de Sandia", y=1.04)
fig.text(0.01, -0.08, "La ventana estrecha rinde 16,6 veces más ciclos que la completa, pero contada en energía "
         "empata con la ventana amplia.\nPor eso la recomendación operativa es 20% a 80%, que entrega la misma "
         "energía con cinco veces menos recambios de celda.",
         fontsize=8.5, color="#555555")
fig.tight_layout()
guardar(fig, "Figura_7_3_dod_y_vida_util.png")

print("\nListo. Figuras en " + OUT)
