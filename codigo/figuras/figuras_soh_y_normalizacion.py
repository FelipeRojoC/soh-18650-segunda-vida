# -*- coding: utf-8 -*-
"""Figuras de SoH y de normalizacion, para el informe y para la reunion.

Genera cinco figuras en informe/figuras/

  Figura_SoH_por_fuente.png          curvas de SoH, un panel por fuente
  Figura_SoH_junto_vs_normalizado.png  el "contra", todo junto con eje de
                                       ciclos y todo junto con eje adimensional
  Figura_normalizacion_dentro_vs_juntas.png  cuanta senal se pierde al juntar celdas
  Figura_cobertura_fuente_tramo.png    celdas por fuente y por tramo de SoH
  Figura_capacidad_nominal.png         el rango de tamanos, que es por que hay que normalizar

Colores, la convencion del proyecto. NMC naranja, LFP azul, y aqua para la
tercera categoria cuando hace falta. Son las ranuras 1 a 3 de una paleta
validada para vision con deficiencia de color, con separacion minima de 9,2
en todas las parejas.

Para correrlo:
    python3 proyecto/figuras_soh_y_normalizacion.py
"""
import glob, os, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap

warnings.filterwarnings("ignore")
RAIZ = "/Users/felipoto/Desktop/BASE DE DATOS"
FIG = f"{RAIZ}/informe/figuras"
os.makedirs(FIG, exist_ok=True)

AZUL, NARANJA, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
TINTA, TINTA2 = "#0b0b0b", "#52514e"
C_QUIM = {"NMC": NARANJA, "LFP": AZUL}
SOH_ALTO, SOH_BAJO = 85.0, 60.0

NOMINAL = {"Tongji": 3.5, "XJTU": 2.0, "HUST": 1.1, "Ampere-Lyon": 1.1,
           "MIT-Stanford": 1.1, "UConn-ILCC": 2.25, "LG-E71A": 69.5,
           "ISU-ILCC": 0.25, "INL": 0.025}
# formato y si la fuente trae serie temporal por ciclo (y por lo tanto las 9 variables)
FORMATO = {"Tongji": "18650", "XJTU": "18650", "HUST": "18650", "Ampere-Lyon": "18650",
           "MIT-Stanford": "18650", "UConn-ILCC": "18650", "LG-E71A": "pouch automotriz",
           "ISU-ILCC": "pouch 502030", "INL": "pouch monocapa"}
POR_CICLO = {"Tongji", "XJTU", "HUST", "Ampere-Lyon", "MIT-Stanford", "UConn-ILCC", "LG-E71A"}

# Mismo criterio que el notebook de la ETL. Batch-5 son celdas de marcha
# aleatoria que se quedan en 20 a 28 % de SoH y Batch-6 son de simulacion de
# satelite, que oscilan entre 80 y 55 % con dientes de sierra porque alternan
# descarga completa y parcial. Las dos distorsionan cualquier grafico y el
# dataset ya las excluye, asi que aca tambien.
EXCLUIR_CELDAS = r"Batch-5|Batch-6"

plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#c9c8c4", "axes.labelcolor": TINTA2,
                     "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.titlecolor": TINTA,
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "axes.grid": True, "grid.color": "#ececea", "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False})


def cargar():
    """Junta las nueve fuentes en una tabla con fuente, quimica, celda, ciclo, soh_pct y capacidad."""
    partes = []
    for f in sorted(glob.glob(f"{RAIZ}/salida_notebook/ciclos/*.csv")):
        d = pd.read_csv(f, usecols=["fuente", "quimica", "celda", "ciclo", "soh_pct",
                                    "aux_cap_descarga_Ah"])
        partes.append(d)
    lg = pd.read_csv(f"{RAIZ}/proyecto/salida_pouch/ciclos_lg/LG_E71A_todas.csv",
                     usecols=["fuente", "quimica", "celda", "ciclo", "soh_pct", "aux_cap_descarga_Ah"])
    partes.append(lg)
    for nom, arch in [("INL", "pouch_INL.csv"), ("ISU-ILCC", "pouch_ISU_ILCC.csv")]:
        d = pd.read_csv(f"{RAIZ}/proyecto/salida_pouch/{arch}",
                        usecols=["fuente", "quimica", "celda", "ciclo", "soh_pct", "nominal_Ah"])
        d["aux_cap_descarga_Ah"] = d["soh_pct"] / 100.0 * d["nominal_Ah"]
        partes.append(d.drop(columns=["nominal_Ah"]))
    g = pd.concat(partes, ignore_index=True)
    g["quimica"] = g["quimica"].replace({"NMC532": "NMC", "NMC811": "NMC"})
    g = g[g["soh_pct"].notna()]
    g = g[~g["celda"].str.contains(EXCLUIR_CELDAS, regex=True, na=False)].copy()
    g["formato"] = g["fuente"].map(FORMATO)
    g["nominal_Ah"] = g["fuente"].map(NOMINAL)
    g["efc"] = g.groupby(["fuente", "celda"])["aux_cap_descarga_Ah"].cumsum() / g["nominal_Ah"]
    return g


def banda(ax):
    ax.axhspan(SOH_BAJO, SOH_ALTO, color="#f3f2ef", zorder=0)
    for y in (SOH_ALTO, SOH_BAJO):
        ax.axhline(y, color="#b9b8b4", lw=0.8, ls="--", zorder=1)


# ============================================================ 1. un panel por fuente
def fig_por_fuente(g):
    orden = sorted(g["fuente"].unique(), key=lambda f: (FORMATO[f] != "18650", f))
    fig, axes = plt.subplots(3, 3, figsize=(12.5, 9.5))
    for ax, fu in zip(axes.ravel(), orden):
        d = g[g["fuente"] == fu]
        quim = d["quimica"].mode().iloc[0]
        col = C_QUIM[quim]
        banda(ax)
        for _, c in d.groupby("celda"):
            ax.plot(c["ciclo"], c["soh_pct"], color=col, lw=0.6, alpha=0.35, zorder=2)
        bajo = d.groupby("celda")["soh_pct"].min()
        eje = "ciclo" if fu in POR_CICLO else "punto de chequeo"
        ax.set_title(f"{fu}  ·  {quim}  ·  {FORMATO[fu]}\n"
                     f"{d['celda'].nunique()} celdas  ·  nominal {NOMINAL[fu]:g} Ah  ·  "
                     f"{(bajo < 70).sum()} bajo 70 %".replace("·", "-"),
                     fontsize=8.5, loc="left")
        ax.set_xlabel(eje, fontsize=8)
        ax.set_ylabel("SoH (%)", fontsize=8)
        ax.set_ylim(20, 105)
    for ax in axes.ravel()[len(orden):]:
        ax.axis("off")
    leg = [Line2D([], [], color=C_QUIM["NMC"], lw=2, label="NMC"),
           Line2D([], [], color=C_QUIM["LFP"], lw=2, label="LFP"),
           Line2D([], [], color="#b9b8b4", lw=1, ls="--", label="ventana 85 a 60 %")]
    fig.legend(handles=leg, loc="upper right", frameon=False, ncol=3, fontsize=9,
               bbox_to_anchor=(0.99, 1.005))
    fig.suptitle("Curvas de estado de salud, una linea por celda, un panel por fuente",
                 fontsize=12, x=0.01, ha="left", color=TINTA)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(f"{FIG}/Figura_SoH_por_fuente.png", dpi=170)
    plt.close(fig)
    print("  Figura_SoH_por_fuente.png")


# ============================================================ 2. el contra
def _etiquetas_sin_choque(ax, puntos, sep=2.6):
    """Coloca los nombres al final de cada linea separandolos para que no se pisen."""
    puntos = sorted(puntos, key=lambda t: t[1])
    ys = [p[1] for p in puntos]
    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] < sep:
            ys[i] = ys[i - 1] + sep
    for (x, y0, txt, col), y in zip(puntos, ys):
        ax.plot(x, y0, "o", ms=4, color=col, mec="white", mew=1, zorder=5)
        ax.annotate(txt, (x, y0), xytext=(x * 1.35, y), fontsize=8, color=TINTA2,
                    va="center", ha="left", zorder=6,
                    arrowprops=dict(arrowstyle="-", color="#c9c8c4", lw=0.7,
                                    shrinkA=2, shrinkB=2))


def fig_junto_vs(g):
    """Responde si las fuentes se pueden juntar, y la respuesta es matizada.

    Se dibuja la mediana de cada fuente y no las 380 celdas, porque con todas
    encima no se distingue nada. El nombre va escrito al final de cada linea,
    asi la identidad no depende del color, que solo marca quimica.
    """
    d = g[g["fuente"].isin(POR_CICLO)].copy()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 6.4))
    for ax, x, tit, sub, xlab in [
        (a1, "ciclo", "Con el eje en numero de ciclo",
         "cada laboratorio ocupa su propia zona, de unos 200 a mas de 7.000 ciclos",
         "numero de ciclo"),
        (a2, "efc", "Con el eje en ciclos equivalentes completos",
         "dividir la carga acumulada por la placa acerca las escalas y NO las alinea",
         "ciclos equivalentes completos")]:
        banda(ax)
        puntos = []
        for fu, df in d.groupby("fuente"):
            col = C_QUIM[df["quimica"].mode().iloc[0]]
            lo, hi = max(df[x].min(), 1.0 if x == "ciclo" else 0.5), df[x].quantile(0.99)
            if not np.isfinite(lo) or hi <= lo:
                continue
            rej = np.geomspace(lo, hi, 80)
            curvas = []
            for _, c in df.groupby("celda"):
                c = c.sort_values(x)
                if c[x].nunique() < 5:
                    continue
                curvas.append(np.interp(rej, c[x], c["soh_pct"], left=np.nan, right=np.nan))
            if not curvas:
                continue
            A = np.vstack(curvas)
            vivas = np.isfinite(A).sum(axis=0)
            m = np.where(vivas >= 2, np.nanmedian(A, axis=0), np.nan)
            p25 = np.where(vivas >= 4, np.nanpercentile(A, 25, axis=0), np.nan)
            p75 = np.where(vivas >= 4, np.nanpercentile(A, 75, axis=0), np.nan)
            ok = np.isfinite(m)
            if ok.sum() < 3:
                continue
            o2 = np.isfinite(p25) & np.isfinite(p75)
            ax.fill_between(rej[o2], p25[o2], p75[o2], color=col, alpha=0.11, lw=0, zorder=2)
            ax.plot(rej[ok], m[ok], color=col, lw=2.2, zorder=3, solid_capstyle="round")
            puntos.append((rej[ok][-1], m[ok][-1],
                           f" {fu}  ({df['celda'].nunique()})", col))
        _etiquetas_sin_choque(ax, puntos)
        ax.set_title(f"{tit}\n{sub}", fontsize=9.5, loc="left")
        ax.set_xlabel(xlab, fontsize=8.5)
        ax.set_ylabel("SoH (%)", fontsize=8.5)
        ax.set_ylim(38, 104)
        ax.set_xscale("log")
        ax.set_xlim(right=ax.get_xlim()[1] * 7)
    leg = [Line2D([], [], color=C_QUIM["NMC"], lw=2.5, label="NMC"),
           Line2D([], [], color=C_QUIM["LFP"], lw=2.5, label="LFP"),
           Line2D([], [], color="#b9b8b4", lw=7, alpha=0.45,
                  label="franja del cuartil 25 al 75"),
           Line2D([], [], color="white", label="entre parentesis, celdas de la fuente")]
    fig.legend(handles=leg, loc="upper left", frameon=False, ncol=4, fontsize=8.5,
               bbox_to_anchor=(0.008, 0.875))
    fig.suptitle("Juntar las fuentes no quiere decir que las curvas se superpongan, y no se "
                 "superponen.\nEl modelo no usa el eje horizontal, usa las variables de cada "
                 "ciclo, y esa comparabilidad es la de la figura de normalizacion",
                 fontsize=11.5, x=0.008, ha="left", color=TINTA)
    fig.tight_layout(rect=[0, 0, 1, 0.82])
    fig.savefig(f"{FIG}/Figura_SoH_junto_vs_normalizado.png", dpi=170)
    plt.close(fig)
    print("  Figura_SoH_junto_vs_normalizado.png")


# ============================================================ 3. la normalizacion
def fig_normalizacion():
    ruta = f"{RAIZ}/proyecto/salida_pouch/normalizacion_dentro_vs_juntas.csv"
    if not os.path.exists(ruta):
        print("  [falta] corre primero proyecto/medir_normalizacion.py"); return
    t = pd.read_csv(ruta)
    NOM = {"voltaje_medio_descarga_V": "Voltaje medio de descarga", "voltaje_min_V": "Voltaje minimo",
           "tiempo_fase_cv_s": "Duracion de la fase CV", "razon_cv": "Razon CV",
           "pendiente_dvdt_media": "Pendiente dV/dt media", "pendiente_dvdt_max": "Pendiente dV/dt maxima",
           "temperatura_C": "Temperatura", "temperatura_media_C": "Temperatura",
           "c_rate_carga": "Tasa de carga", "q_cv_frac": "Carga en fase CV / nominal",
           "dvdq_norm": "Pendiente dV/dQ normalizada"}
    conj = [c for c in ["NMC", "LFP", "LG-E71A"] if c in t["conjunto"].unique()]
    fig, axes = plt.subplots(1, len(conj), figsize=(14, 6.2), sharex=True)
    if len(conj) == 1: axes = [axes]
    for ax, c in zip(axes, conj):
        d = t[t["conjunto"] == c].dropna(subset=["rho_dentro", "rho_juntas"])
        d = d.sort_values("pierde_al_juntar")
        y = np.arange(len(d)); h = 0.38
        ax.barh(y + h / 2, d["rho_dentro"].abs(), height=h - 0.04, color=AZUL, zorder=3)
        ax.barh(y - h / 2, d["rho_juntas"].abs(), height=h - 0.04, color=NARANJA, zorder=3)
        for i, (_, r) in enumerate(d.iterrows()):
            if r["alerta_confusion"]:
                ax.text(1.02, i, "confusion", va="center", fontsize=7, color="#e34948")
        ax.set_yticks(y, [NOM.get(v, v) for v in d["variable"]], fontsize=8)
        n = int(d["celdas_medidas"].max())
        ax.set_title(f"{c}  -  hasta {n} celdas medidas", fontsize=10, loc="left")
        ax.set_xlabel("fuerza de la relacion con el SoH  |rho de Spearman|", fontsize=8.5)
        ax.set_xlim(0, 1.18)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.grid(axis="y", visible=False)
    leg = [Line2D([], [], color=AZUL, lw=7, label="medido DENTRO de cada celda (mediana)"),
           Line2D([], [], color=NARANJA, lw=7, label="medido JUNTANDO todas las celdas")]
    fig.legend(handles=leg, loc="upper left", frameon=False, ncol=2, fontsize=9,
               bbox_to_anchor=(0.008, 0.925))
    fig.suptitle("Por que hay que normalizar. La relacion con el estado de salud es fuerte dentro de cada\n"
                 "celda y se deshace al juntar celdas. En rojo, las que solo informan al juntar",
                 fontsize=12, x=0.008, ha="left", color=TINTA)
    fig.tight_layout(rect=[0, 0, 1, 0.87])
    fig.savefig(f"{FIG}/Figura_normalizacion_dentro_vs_juntas.png", dpi=170)
    plt.close(fig)
    print("  Figura_normalizacion_dentro_vs_juntas.png")


# ============================================================ 4. cobertura
def fig_cobertura(g):
    bordes = [(85, 200, "sobre 85"), (80, 85, "85 a 80"), (75, 80, "80 a 75"), (70, 75, "75 a 70"),
              (65, 70, "70 a 65"), (60, 65, "65 a 60"), (0, 60, "bajo 60")]
    fuentes = sorted(g["fuente"].unique(), key=lambda f: (FORMATO[f] != "18650", f))
    M = np.zeros((len(fuentes), len(bordes)), int)
    for i, fu in enumerate(fuentes):
        d = g[g["fuente"] == fu]
        for j, (a, b, _) in enumerate(bordes):
            M[i, j] = d[(d["soh_pct"] >= a) & (d["soh_pct"] < b)]["celda"].nunique()
    cmap = LinearSegmentedColormap.from_list("azul", ["#ffffff", AZUL])
    fig, ax = plt.subplots(figsize=(12, 5.4))
    ax.imshow(np.sqrt(M), cmap=cmap, aspect="auto")
    ax.set_xticks(range(len(bordes)), [b[2] for b in bordes], fontsize=9)
    ax.set_yticks(range(len(fuentes)),
                  [f"{f}  ({FORMATO[f]}, {NOMINAL[f]:g} Ah)" for f in fuentes], fontsize=8.5)
    # Marca cuales sirven para entrenar. Una fuente solo entrena si trae serie
    # temporal por ciclo, porque de ahi salen las nueve variables de entrada.
    # INL trae solo capacidad por ciclo e ISU-ILCC solo puntos de chequeo, asi
    # que sus celdas sirven para la curva de degradacion y no para el modelo.
    for i, f in enumerate(fuentes):
        entrena = f in POR_CICLO
        ax.text(len(bordes) - 0.35, i, "entrena" if entrena else "solo curva",
                va="center", ha="left", fontsize=8,
                color=AQUA if entrena else "#e34948",
                fontweight="bold" if not entrena else "normal")
    lim = np.sqrt(M).max() * 0.55
    for i in range(len(fuentes)):
        for j in range(len(bordes)):
            if M[i, j]:
                ax.text(j, i, M[i, j], ha="center", va="center", fontsize=8.5,
                        color="white" if np.sqrt(M[i, j]) > lim else TINTA)
    ax.grid(visible=False)
    ax.set_xlabel("tramo de estado de salud (%)", fontsize=9)
    ax.set_title("Celdas con al menos un ciclo en cada tramo. El numero es celdas, no ciclos.\n"
                 "A la derecha, si la fuente entrega las nueve variables de entrada o solo la curva",
                 fontsize=11, loc="left", color=TINTA)
    fig.tight_layout()
    fig.savefig(f"{FIG}/Figura_cobertura_fuente_tramo.png", dpi=170)
    plt.close(fig)
    print("  Figura_cobertura_fuente_tramo.png")


# ============================================================ 5. el rango de tamanos
def fig_nominal(g):
    d = (g.groupby("fuente").agg(celdas=("celda", "nunique")).reset_index())
    d["nominal_Ah"] = d["fuente"].map(NOMINAL)
    d["formato"] = d["fuente"].map(FORMATO)
    d = d.sort_values("nominal_Ah")
    col = [AQUA if f != "18650" else AZUL for f in d["formato"]]
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    y = np.arange(len(d))
    ax.barh(y, d["nominal_Ah"], color=col, height=0.6, zorder=3)
    for i, (_, r) in enumerate(d.iterrows()):
        ax.text(r["nominal_Ah"] * 1.15, i, f"{r['nominal_Ah']:g} Ah   ({r['celdas']} celdas, {r['formato']})",
                va="center", fontsize=8.5, color=TINTA2)
    ax.set_yticks(y, d["fuente"], fontsize=9)
    ax.set_xscale("log")
    ax.set_xlim(0.015, 900)
    ax.set_xlabel("capacidad nominal (Ah), escala logaritmica", fontsize=9)
    ax.grid(axis="y", visible=False)
    r = d["nominal_Ah"].max() / d["nominal_Ah"].min()
    ax.set_title(f"El rango de tamanos es de {r:.0f} veces, de {d['nominal_Ah'].min()*1000:.0f} mAh a "
                 f"{d['nominal_Ah'].max():g} Ah.\nNinguna variable con unidades de carga, energia o "
                 "tiempo\nse puede comparar entre fuentes sin dividir por la placa",
                 fontsize=11, loc="left", color=TINTA)
    ax.legend(handles=[Line2D([], [], color=AZUL, lw=7, label="18650"),
                       Line2D([], [], color=AQUA, lw=7, label="pouch")],
              loc="lower right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{FIG}/Figura_capacidad_nominal.png", dpi=170)
    plt.close(fig)
    print("  Figura_capacidad_nominal.png")


if __name__ == "__main__":
    print("cargando las nueve fuentes...")
    g = cargar()
    print(f"  {g['celda'].nunique()} celdas, {len(g)} filas, {g['fuente'].nunique()} fuentes")
    fig_por_fuente(g)
    fig_junto_vs(g)
    fig_normalizacion()
    fig_cobertura(g)
    fig_nominal(g)
    print(f"\nlistas en {FIG}")
