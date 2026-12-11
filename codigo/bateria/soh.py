# -*- coding: utf-8 -*-
"""Calculo del estado de salud (SoH) y verificacion de cobertura.

El SoH se define como la capacidad de descarga del ciclo dividida por la
capacidad NOMINAL de la celda comercial, en porcentaje. Se normaliza por la
nominal y no por la capacidad inicial medida porque asi los valores son
comparables entre celdas y entre fuentes distintas.

La capacidad de descarga se usa UNICAMENTE para construir el SoH. Nunca entra
como variable predictora: hacerlo seria circular, porque el objetivo se calcula
a partir de ella.
"""
import numpy as np
import pandas as pd
from . import config as cfg


def capacidad_descarga_por_ciclo(trozo):
    """Integra la corriente negativa de cada ciclo para obtener la capacidad
    de descarga en Ah.

        Q = |integral de I dt| / 3600      para I < 0

    Se integra por trapecios sobre la serie temporal. Devuelve una Serie
    indexada por numero de ciclo.
    """
    salida = {}
    for ciclo, g in trozo.groupby("ciclo", sort=True):
        g = g.sort_values("t_s")
        d = g[g["I_A"] < 0]
        if len(d) < 3:
            continue
        q = abs(np.trapezoid(d["I_A"].to_numpy(), d["t_s"].to_numpy())) / 3600.0
        if np.isfinite(q) and q > 0:
            salida[int(ciclo)] = q
    return pd.Series(salida, name="capacidad_descarga_Ah").sort_index()


def soh_desde_capacidad(q, nominal_Ah):
    """Convierte capacidad de descarga en SoH limpio y suavizado.

    Tres pasos, cada uno justificado por lo que se midio en los datos:

    1. Normalizar por la capacidad nominal.
    2. Descartar lo fisicamente imposible (fuera de 20-110 %). En Sandia se
       encontraron ciclos con SoH de 198 %, claramente errores de medicion.
    3. Suavizar con mediana movil centrada de 15 ciclos. Sin suavizar, el SoH
       rebota hasta 19 puntos entre ciclos consecutivos por ruido del equipo
       y por ciclos medidos en otras condiciones.
    """
    if q is None or len(q) == 0 or not nominal_Ah:
        return pd.Series(dtype=float)
    s = 100.0 * q / float(nominal_Ah)
    s = s[(s >= cfg.SOH_MIN_VALIDO) & (s <= cfg.SOH_MAX_VALIDO)]
    if len(s) < cfg.VENTANA_SUAVIZADO:
        return pd.Series(dtype=float)
    return s.rolling(cfg.VENTANA_SUAVIZADO, center=True, min_periods=5).median().dropna()


def en_ventana(soh):
    """Marca que ciclos caen dentro de la ventana de estudio 85-60 %."""
    return (soh >= cfg.SOH_BAJO) & (soh <= cfg.SOH_ALTO)


def asignar_tramo(soh):
    """Asigna cada ciclo a su tramo de 5 puntos de SoH.

    Devuelve etiquetas como '80-85', '75-80', ... y NaN fuera de la ventana.
    El borde superior se incluye en el tramo mas alto.
    """
    bordes = np.arange(cfg.SOH_BAJO, cfg.SOH_ALTO + cfg.TRAMO_PUNTOS, cfg.TRAMO_PUNTOS)
    etiquetas = [f"{int(bordes[i])}-{int(bordes[i+1])}" for i in range(len(bordes) - 1)]
    return pd.cut(soh, bins=bordes, labels=etiquetas, include_lowest=True, right=True)


def resumen_celda(fuente, celda, quimica, soh):
    """Una fila de resumen por celda, para la tabla de cobertura del hito H-1."""
    if len(soh) == 0:
        return dict(fuente=fuente, celda=celda, quimica=quimica, ciclos_totales=0,
                    soh_inicial=np.nan, soh_minimo=np.nan, ciclos_en_ventana=0,
                    entra_en_ventana=False, recorrido_en_ventana=np.nan, tramos_cubiertos=0)
    dentro = soh[en_ventana(soh)]
    tramos = asignar_tramo(dentro).dropna().unique() if len(dentro) else []
    return dict(
        fuente=fuente, celda=celda, quimica=quimica,
        ciclos_totales=int(len(soh)),
        soh_inicial=float(soh.iloc[:5].median()),
        soh_minimo=float(soh.min()),
        ciclos_en_ventana=int(len(dentro)),
        entra_en_ventana=bool(len(dentro) > 0),
        recorrido_en_ventana=(float(dentro.max() - dentro.min()) if len(dentro) else np.nan),
        tramos_cubiertos=int(len(tramos)),
    )
