# -*- coding: utf-8 -*-
"""Arbol de decision de segunda vida, vertical, con entrada medida y ciclo de reevaluacion."""
import os
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

RAIZ="/Users/felipoto/Desktop/BASE DE DATOS"
SAL=os.path.join(RAIZ,"Entregables","10_Matriz_Segunda_Vida")
R=pd.read_csv(os.path.join(SAL,"tablas","02_matriz_decision.csv"))
def n(q,e,b):
    s=R[(R.quimica==q)&(R.estado==e)&(R.comportamiento==b)]
    return int(s.celdas.iloc[0]) if len(s) else 0

AQUA_OSC,AQUA="#0f7a55","#1baf7a"
TINTA,LINEA,BORDE="#222222","#8a949e","#aab3bc"
plt.rcParams.update({"font.family":"Times New Roman","text.color":TINTA})

COL={"Exigencia alta":("#dff0e6",AQUA_OSC),
     "Exigencia media":("#e8f4ec",AQUA),
     "Exigencia media con control":("#eef4dc","#7a8f2e"),
     "Exigencia baja":("#fdeedd","#c0671f"),
     "Exigencia baja vigilada":("#fbe0d6","#b4502a"),
     "Reciclaje":("#f0d9d9","#9b3b3b")}
VENT={"Exigencia alta":("0 a 100%","1C","1,66"),
      "Exigencia media":("20 a 80%","0,5C","5,69"),
      "Exigencia media con control":("20 a 80%","0,5C","5,69"),
      "Exigencia baja":("40 a 60%","0,5C","5,52"),
      "Exigencia baja vigilada":("40 a 60%","0,3C","5,52")}

fig,ax=plt.subplots(figsize=(13.6,9.2),dpi=300); ax.axis("off")
ax.set_xlim(-1.2,41); ax.set_ylim(0,27.5)

def caja(cx,cy,w,h,txt,fc="#ffffff",ec=BORDE,fs=7.6,bold=False,lw=1.0):
    ax.add_patch(FancyBboxPatch((cx-w/2,cy-h/2),w,h,
        boxstyle="round,pad=0.12,rounding_size=0.32",facecolor=fc,edgecolor=ec,
        linewidth=lw,zorder=2))
    ax.text(cx,cy,txt,ha="center",va="center",fontsize=fs,zorder=3,linespacing=1.6,
            fontweight="bold" if bold else "normal")
def recto(x,y0,y1):
    ax.add_patch(FancyArrowPatch((x,y0),(x,y1),arrowstyle="-|>",mutation_scale=9,
                 color=LINEA,lw=1.0,zorder=1))
def codo(x0,y0,x1,y1,txt=None,fs=7.0):
    ym=(y0+y1)/2
    ax.plot([x0,x0],[y0,ym],color=LINEA,lw=1.0,zorder=1,solid_capstyle="round")
    ax.plot([x0,x1],[ym,ym],color=LINEA,lw=1.0,zorder=1,solid_capstyle="round")
    ax.add_patch(FancyArrowPatch((x1,ym),(x1,y1),arrowstyle="-|>",mutation_scale=9,
                 color=LINEA,lw=1.0,zorder=1))
    if txt: ax.text(x1,ym+0.28,txt,fontsize=fs,color="#5a6672",ha="center",va="bottom",
                    bbox=dict(fc="white",ec="none",pad=1.4))

XR=20.0
# ---------------------------------------- entrada y de donde sale el SoH
caja(XR,26.3,16.0,1.5,"Celda 18650 retirada de su primer uso","#eef1f4","#9aa5b1",fs=9.2,bold=True)
caja(XR,23.4,20.0,2.1,
     "¿De dónde sale el SoH?   Se le aplica un ciclo de caracterización CC-CV y la herramienta\n"
     "de estimación del producto 6.1 devuelve el estado de salud, con error de 2,53 puntos en NMC\n"
     "y de 2,27 en LFP. No hace falta conocer el historial del equipo del que se retiró.",
     "#f3f8f5",AQUA_OSC,fs=7.8)
recto(XR,25.55,24.55)
caja(XR,20.3,18.0,1.8,
     "Nivel 1 y 2   ¿Qué química es y con qué SoH llega?\n"
     "NMC   verde 72,0%   rojo 64,5%            LFP   verde 73,0%   rojo 65,5%",
     "#ffffff",BORDE,fs=8.4)
recto(XR,22.35,21.30)

# ---------------------------------------- nivel 2
EST={"Apta":(8.9,6.8,"#e8f4ec",AQUA,"SoH sobre el verde"),
     "Condicionada":(26.7,6.8,"#fdf4e6","#c0671f","SoH entre ambos umbrales"),
     "Reciclaje":(37.4,3.4,"#f0d9d9","#9b3b3b","SoH bajo el rojo")}
for k,(cx,w,fc,ec,et) in EST.items():
    caja(cx,17.1,w,1.3,k,fc,ec,fs=9.2,bold=True)
    codo(XR,19.40,cx,17.80,et)

# ---------------------------------------- nivel 3
COMP=[("Estable","sin segundo codo\naceleración bajo 1,00 NMC\no bajo 1,05 LFP",
       "Exigencia alta","Exigencia media"),
      ("Progresivo","sin segundo codo\naceleración hasta 2,20 NMC\no hasta 1,30 LFP",
       "Exigencia media","Exigencia baja"),
      ("Quiebre tardío","segundo codo\nbajo 81% de SoH",
       "Exigencia media con control","Exigencia baja vigilada"),
      ("Quiebre temprano","segundo codo\nsobre 81% de SoH",
       "Exigencia baja vigilada","Exigencia baja vigilada")]
XS={"Apta":[2.6,6.8,11.0,15.2],"Condicionada":[21.0,24.8,28.6,32.4]}
W ={"Apta":3.95,"Condicionada":3.50}
for est in ("Apta","Condicionada"):
    cx=EST[est][0]
    caja(cx,14.4,EST[est][1],1.1,"Nivel 3   ¿Cómo se degradó en su primer uso?","#ffffff",BORDE,fs=7.9)
    recto(cx,16.45,14.95)
    for j,(b,regla,da,dc) in enumerate(COMP):
        x=XS[est][j]; w=W[est]
        caja(x,11.1,w,2.25,"%s\n%s"%(b,regla),"#ffffff","#c3ccd4",fs=6.8)
        codo(cx,13.85,x,12.23)
        d=da if est=="Apta" else dc
        fc,ec=COL[d]; v,t,a=VENT[d]
        caja(x,7.0,w,2.85,"%s\nventana %s\ncarga %s\n%s años\nNMC %d, LFP %d"%(
             d,v,t,a,n("NMC",est,b),n("LFP",est,b)),fc,ec,fs=6.8,lw=1.3)
        recto(x,9.97,8.43)
fc,ec=COL["Reciclaje"]
caja(37.4,7.0,3.4,2.85,"Reciclaje\n\nno se\nreutiliza\n\nNMC %d, LFP %d"%(
     n("NMC","Reciclaje","cualquiera"),n("LFP","Reciclaje","cualquiera")),fc,ec,fs=7.0,bold=True,lw=1.3)
recto(37.4,16.45,8.43)

# ---------------------------------------- cierre, que pasa al terminar la segunda vida
caja(17.5,3.5,34.0,1.9,
     "Al cumplir los años indicados la celda NO va directo a reciclaje.\n"
     "Se le repite el ciclo de caracterización, se vuelve a estimar su SoH y reingresa al árbol por arriba.\n"
     "Solo cuando ese nuevo SoH cae bajo el umbral rojo de su química termina en reciclaje.",
     "#f3f8f5",AQUA_OSC,fs=8.0)
for x in [2.6,6.8,11.0,15.2,21.0,24.8,28.6,32.4]:
    ax.plot([x,x],[5.575,4.85],color=LINEA,lw=0.9,zorder=1)
ax.plot([2.6,32.4],[4.85,4.85],color=LINEA,lw=0.9,zorder=1)
ax.add_patch(FancyArrowPatch((17.5,4.85),(17.5,4.45),arrowstyle="-|>",mutation_scale=9,
             color=LINEA,lw=1.0,zorder=1))
# flecha de retorno hacia la caracterizacion
ax.plot([0.5,-0.6],[3.5,3.5],color=AQUA_OSC,lw=1.1,ls=(0,(5,3)),zorder=1)
ax.plot([-0.6,-0.6],[3.5,23.4],color=AQUA_OSC,lw=1.1,ls=(0,(5,3)),zorder=1)
ax.add_patch(FancyArrowPatch((-0.6,23.4),(9.9,23.4),arrowstyle="-|>",mutation_scale=9,
             color=AQUA_OSC,lw=1.1,ls=(0,(5,3)),zorder=1))
ax.text(-0.25,13.5,"se vuelve a medir",fontsize=7.4,color=AQUA_OSC,rotation=90,
        ha="center",va="center",style="italic",bbox=dict(fc="white",ec="none",pad=1.5))

ax.text(XR,1.45,"Los años son de referencia y salen de la Tabla VII-3, medida sobre celdas idénticas de Sandia, "
        "bajo el supuesto de una carga completa equivalente por día.",
        fontsize=7.6,ha="center",color="#5a6672",style="italic")
ax.text(XR,0.75,"El conteo indica cuántas de las 337 celdas del conjunto caen en cada hoja.",
        fontsize=7.6,ha="center",color="#5a6672",style="italic")
plt.tight_layout()
fig.savefig(os.path.join(SAL,"figuras","arbol_de_decision.png"),dpi=300,
            facecolor="white",bbox_inches="tight")
print("listo")
