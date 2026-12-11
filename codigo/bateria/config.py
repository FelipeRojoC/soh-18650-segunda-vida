# -*- coding: utf-8 -*-
"""Configuracion central del proyecto.

Ventana de estudio, capacidades nominales y fuentes seleccionadas.
Todo lo que sea un numero fijo vive aqui y no disperso en el codigo.
"""
from pathlib import Path

RAIZ = Path("/Users/felipoto/Desktop/BASE DE DATOS")
DESCARGAS = RAIZ / "descargas"
SALIDA = RAIZ / "proyecto" / "salida"
SALIDA.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- ventana
SOH_ALTO = 85.0          # borde superior de la ventana de estudio
SOH_BAJO = 60.0          # borde inferior
TRAMO_PUNTOS = 5.0       # ancho de cada tramo, en puntos de SoH

# ------------------------------------------------- limpieza del SoH
SOH_MAX_VALIDO = 110.0   # por encima es error de medicion
SOH_MIN_VALIDO = 20.0    # por debajo es error o celda muerta
VENTANA_SUAVIZADO = 15   # mediana movil centrada, en ciclos
RACHA_SOSTENIDA = 20     # ciclos que un umbral debe sostenerse

# ------------------------------------------------------------- fuentes
# El SoH se normaliza por la capacidad NOMINAL de cada celda comercial,
# no por la capacidad inicial medida: asi es comparable entre fuentes.
FUENTES = {
    "Tongji": dict(quimica="NMC", nominal_Ah=3.5, celda="NCM 811",
                    carpeta="05_Tongji_University", rol="nucleo",
                    temperatura="consigna"),
    "XJTU": dict(quimica="NMC", nominal_Ah=2.0, celda="LISHEN NCM 523",
                    carpeta="04_XJTU", rol="validacion_externa",
                    temperatura="medida"),
    "HUST": dict(quimica="LFP", nominal_Ah=1.1, celda="A123 APR18650M1A",
                    carpeta="03_HUST", rol="nucleo",
                    temperatura="consigna"),
    "Ampere-Lyon": dict(quimica="LFP", nominal_Ah=1.1, celda="A123 18650",
                    carpeta="06_Ampere_Lyon", rol="validacion_externa",
                    temperatura="consigna"),
    "MIT-Stanford": dict(quimica="LFP", nominal_Ah=1.1, celda="A123 APR18650M1A",
                    carpeta="02_MIT_Stanford_TRI", rol="tramo_superior",
                    temperatura="medida"),
    "KIT": dict(quimica="NMC", nominal_Ah=3.0, celda="LG INR18650HG2",
                    carpeta="07_KIT", rol="nucleo_nmc",
                    temperatura="medida"),
    "Sandia": dict(quimica="NMC+LFP", nominal_Ah=None, celda="LG 18650HG2 / A123",
                    carpeta="01_Sandia_National_Labs", rol="contraste_condiciones",
                    temperatura="consigna"),
}
SANDIA_NOMINAL = {"NMC": 3.0, "LFP": 1.1}

# Fuentes que entregan serie temporal completa (V, I, t) y por tanto
# permiten calcular las 12 variables derivadas.
CON_SERIE = ["Tongji", "XJTU", "HUST", "Ampere-Lyon", "MIT-Stanford"]

# KIT se anade en cuanto esten sus archivos en descargas/07_KIT/raw.
# Entrega capacidad e impedancia por chequeo, mas registros crudos opcionales.
# Es la unica fuente NMC con temperatura medida en un rango amplio (0 a 40 C).
KIT_DISPONIBLE = (DESCARGAS / "07_KIT" / "raw" / "cell_eocv2.zip").exists()
if KIT_DISPONIBLE:
    CON_SERIE.append("KIT")

# Esquema que devuelve todo lector de serie temporal
COLS_SERIE = ["fuente", "quimica", "celda", "ciclo", "t_s", "V", "I_A", "T_C"]
