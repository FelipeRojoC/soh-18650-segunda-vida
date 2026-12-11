# -*- coding: utf-8 -*-
"""Atajo. Llama al arbol de decision que vive en
Entregables/10_Matriz_Segunda_Vida/clasificar_celda.py

Se puede correr desde la raiz del proyecto y acepta rutas relativas a esa carpeta,
por ejemplo  python3 clasificar_celda.py ejemplos/curva_ejemplo_NMC_estable.csv --quimica NMC
"""
import os, sys, runpy

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "Entregables", "10_Matriz_Segunda_Vida")
REAL = os.path.join(BASE, "clasificar_celda.py")

args = sys.argv[1:]
for i, a in enumerate(args):
    if a.startswith("-") or os.path.exists(a):
        continue
    alt = os.path.join(BASE, a)
    if os.path.exists(alt):
        args[i] = alt

sys.argv = [REAL] + args
runpy.run_path(REAL, run_name="__main__")
