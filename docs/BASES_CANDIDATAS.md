# Bases de datos candidatas — 18650, NMC/LFP, con SoH profundo

Búsqueda del 29-09-2026. Criterio obligatorio: **formato 18650**, química **NMC/NCM o LFP**, y celdas
cicladas **muy por debajo del 80 % de SoH**, que es donde las bases actuales se quedan cortas.

---

## ⭐ 1. KIT — LG INR18650HG2 (NMC) — LA MEJOR CANDIDATA

| | |
|---|---|
| **Celda** | LG **INR18650HG2** — 18650 ✅, cátodo **NMC** ✅, ánodo grafito + SiO, 3,0 Ah |
| **Celdas** | **228**, envejecidas casi **600 días** |
| **SoH alcanzado** | **40-50 % de la capacidad nominal** — explícitamente más allá de la rodilla |
| **Condiciones** | **76 combinaciones**: 4 temperaturas de 0 a 40 °C, distintos SOC, distintas tasas de carga y descarga |
| **Tipos de ensayo** | Envejecimiento calendario (16), cíclico (48) y perfiles de conducción (12) |
| **Datos** | Capacidad **e impedancia** en cada chequeo + registros crudos a **2 s de resolución**. Más de 3.000 millones de puntos |
| **Licencia** | CC-BY 4.0 |

**Paper:** Luh, M. & Blank, T. (2024). *Comprehensive battery aging dataset: capacity and impedance
fade measurements of a lithium-ion NMC/C-SiO cell*. **Nature Scientific Data**.
https://www.nature.com/articles/s41597-024-03831-x

**Datos:**
- Resultados (v1): https://doi.org/10.35097/1947
- Registros crudos (v2): https://zenodo.org/records/14555843 · https://radar.kit.edu/radar/en/dataset/kww7jv8ajuvchcah
- Addendum: https://doi.org/10.35097/krk531nmj4bsshha

**Por qué es la mejor para este proyecto:**

1. **Llega al 40-50 % de SoH.** Los autores dicen explícitamente que siguieron *más allá* del punto
   habitual de 70-80 % para capturar el comportamiento después de la rodilla. Es exactamente el rango
   que falta en MIT-Stanford, HUST y Tongji
2. **Es la misma celda que las NMC de Sandia** — LG 18650HG2. Comparación directa entre ambas bases,
   sin el sesgo de fabricante
3. **La temperatura sí varía** (0 a 40 °C), y además en un rango más amplio que Sandia (15-35 °C).
   Cubre el lado frío, donde medimos que el NMC se degrada 2,5 veces más rápido
4. **Trae impedancia medida**, que ninguna base actual aporta salvo Ampère-Lyon
5. Publicada en Nature Scientific Data, con revisión por pares del propio dataset

⚠️ **Es muy grande** (3.000 millones de puntos). Conviene empezar por los datos de resultados
(capacidad e impedancia por chequeo), que es el nivel de agregación que pide el anteproyecto, y dejar
los registros crudos de 2 s para después.

---

## 2. LFP 18650 con C-rate variado

| | |
|---|---|
| **Celda** | LFP 18650, 1,25 Ah, ventana 2,50-3,65 V |
| **Condiciones** | 6 grupos: descarga a 0,5C / 1C / 2C / 3C (carga fija 0,5C), y carga a 1C / 2C (descarga fija 0,5C) |
| **Temperatura** | 25 °C, constante |
| **Equipo** | Solartron 1470E con software MSTAT |
| **Formato** | Excel, un libro por ciclo. ZIP de 2,26 GB |
| **Muestreo** | Cada 50 ciclos al principio, cada 100 después |
| **Licencia** | CC-BY 4.0 |

**Datos:** https://doi.org/10.5281/zenodo.22286450 (septiembre 2026)

⚠️ **Falta verificar hasta qué SoH llega** — la descripción no lo dice. Hay que descargarla y medirlo.
Aporta variación de C-rate en LFP, que hoy solo tienes en Sandia.

---

## 3. Celdas reales de segunda vida — solo caracterización

Estas **no tienen curvas de ciclado**, sino una medición por celda de capacidad y resistencia interna.
No sirven para estimar SoH a partir del ciclado, pero sí como **conjunto de validación de la
clasificación**: son celdas realmente degradadas, con su clase real.

### 3.1 CERBEA — 360 celdas recicladas
- **360 celdas 18650 recicladas** de distintos fabricantes
- Capacidad nominal, capacidad medida, voltaje, **resistencia interna**, % de capacidad restante
- Incluye fotografía de cada celda para inspección visual
- https://doi.org/10.5281/zenodo.14878726
- ⚠️ Química mezclada, hay que filtrar NMC/LFP

### 3.2 Celdas recuperadas de portátiles — 92 celdas
- **92 celdas 18650** extraídas de baterías de portátil al final de su vida
- Capacidad descargada, perfiles de voltaje de carga y descarga, **resistencia interna** (3 réplicas
  por celda), fabricante y **etiqueta de química** (LCO, NMC, NCA, LMO)
- Paper en PLOS ONE: *Clustering recovered 18650 lithium-ion cells to improve homogeneity in
  second-life battery pack construction*
- https://doi.org/10.5281/zenodo.20317410 (mayo 2026)
- ⚠️ Hay que filtrar solo las NMC

---

## ❌ Revisadas y descartadas

| Base | Por qué no sirve |
|---|---|
| **UConn-ISU-ILCC** — 64 celdas LithiumWerks APR18650M1B (LFP) | 18650 y LFP ✅ pero **se detiene en el 80 %**. Mismo problema que MIT-Stanford. https://digitalcommons.lib.uconn.edu/reil_datasets/1/ |
| **Second-life grid storage** (OSF) | Es **21700**, no 18650. Solo 6 celdas y llegan al 86 % |
| **Multi-stage aging dataset** (Nature 2024) | Samsung INR**21700**-50E. 279 celdas, pero formato equivocado |
| **CALCE INR 18650-20R** | 18650 y NMC ✅ pero los ensayos son de estimación de SOC y perfiles de conducción, **no envejecimiento largo**. https://calce.umd.edu/battery-data |
| **CALCE A123** | LFP ✅ pero es **26650**, no 18650 |
| **NASA PCoE** | 18650 pero química **LCO**, y solo 30 % de pérdida de capacidad |
| **Oxford** (en BatteryArchive) | **Pouch** LCO |
| **HNEI** (en BatteryArchive) | 18650 pero cátodo **mezclado NMC-LCO** |
| **INR18650-LG-3500-MJ1** (Zenodo) | Es caracterización de electrodos extraídos, no ciclado de celda completa |

---

## Resumen de la decisión

**Lo que resuelve KIT:** hoy tu hueco es NMC degradado. Solo 9 celdas NMC bajan del 60 % en todo lo que
tienes (XJTU 8 + Sandia 9 aprox.), y **ninguna baja del 55 %**. KIT aporta 228 celdas NMC hasta el
40-50 %, con la misma celda física que Sandia.

**Lo que sigue pendiente en LFP:** Ampère-Lyon sigue siendo tu mejor fuente (20 celdas de 33 a 65 %).
La candidata 2 podría sumar variación de C-rate, pero hay que verificar su profundidad antes de bajarla.

**Orden sugerido:**
1. **KIT, datos de resultados** — cierra el hueco de NMC profundo
2. **LFP Zenodo 22286450** — verificar profundidad primero, 2,26 GB
3. **CERBEA y celdas de portátil** — como validación externa de la clasificación
