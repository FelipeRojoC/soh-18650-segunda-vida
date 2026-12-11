# Fórmulas para calcular los 8 parámetros en todas las bases

Complemento de `VARIABLES.md`. Todo se calcula sobre la serie temporal agrupada **por ciclo**,
que es el nivel que define el anteproyecto.

---

## Resumen: qué se puede calcular y dónde

| # | Parámetro | ¿En las 6 bases? | Cómo |
|---|---|:--:|---|
| 1 | Voltaje máx/mín/medio | ✅ **sí** | agregación por ciclo |
| 2 | Corriente / régimen (C-rate) | ✅ **sí** | metadatos o `I / C_nom` |
| 3 | Temperatura | ✅ **sí** | medida donde exista, consigna donde no |
| 4 | Capacidad carga/descarga | ✅ **sí** | integración de corriente |
| 5 | Eficiencia coulómbica | ✅ **sí** | cociente de capacidades |
| 6 | DoD | ✅ **sí** | `Q_dchg / Q_nom` |
| 7 | N.º de ciclos | ✅ **sí** | directo |
| 8 | **Resistencia interna** | ⚠️ **5 de 6** | DCIR por escalón de corriente. **Imposible en Sandia** |

**Solo hay un hueco real: la resistencia interna en Sandia**, porque no entrega corriente ni serie
temporal, únicamente agregados por ciclo. No hay fórmula que lo resuelva — el dato no está.

---

## Unidades de cada base (para convertir antes de aplicar nada)

| Base | Tiempo | Corriente | Capacidad | Voltaje | Nota |
|---|---|---|---|---|---|
| Sandia | s | — | Ah | V | solo agregados por ciclo |
| MIT-Stanford | **s** | **A** | **Ah** | V | ya en SI |
| HUST | s | **mA** | **mAh** | V | dividir por 1000 |
| XJTU | **min** (se reinicia en cada ciclo) | A | Ah | V | multiplicar por 60 |
| Tongji | s | **mA** | **mAh** | V | dividir por 1000. Separador `,` |
| Ampère-Lyon | s | A | Ah | V | **separador `;`** |

```python
# Homologación a SI antes de cualquier fórmula
t_s = t_min * 60          # XJTU
I_A = I_mA / 1000.0       # HUST, Tongji
Q_Ah = Q_mAh / 1000.0     # HUST, Tongji
```

---

## 1. Voltajes por ciclo

```
V_max(n)       = max{ V(t) : t ∈ ciclo n }
V_min(n)       = min{ V(t) : t ∈ ciclo n }
V_medio_chg(n) = promedio{ V(t) : I(t) > 0 }
V_medio_dchg(n)= promedio{ V(t) : I(t) < 0 }
```

```python
g = df[df.ciclo == n]
v_max  = g.V.max()
v_min  = g.V.min()
v_c    = g.loc[g.I > 0, "V"].mean()
v_d    = g.loc[g.I < 0, "V"].mean()
```

**Sandia ya los trae hechos** en `*__voltaje_max_min.csv` (`v_max`, `v_min`, `v_c_mean`, `v_d_mean`).
**XJTU trae los medios y medianos** en su `summary`.

---

## 2. Corriente y régimen de ciclado (C-rate)

```
C-rate = |I| / C_nom              [I en A, C_nom en Ah]
```

`C_nom` por base: Sandia NMC 3,0 · Sandia LFP 1,1 · MIT-Stanford 1,1 · HUST 1,1 ·
XJTU 2,0 · Tongji 3,5 · Ampère-Lyon 1,1 Ah

```python
C_rate_chg  = g.loc[g.I > 0, "I"].abs().mean() / C_nom
C_rate_dchg = g.loc[g.I < 0, "I"].abs().mean() / C_nom
```

**Sandia ya lo trae** como `crate_c` y `crate_d` en `_celdas_metadata.csv`.

El **régimen** (tipo de etapa) sale del signo de la corriente:

```python
regimen = np.sign(I)      #  +1 carga · −1 descarga · 0 reposo
etapa   = (np.sign(I).diff() != 0).cumsum()     # equivale al Step Index
```

---

## 3. Temperatura

**Donde está medida** (MIT-Stanford, XJTU):
```
T_max(n)   = max{ T(t) : t ∈ ciclo n }
T_media(n) = promedio{ T(t) : t ∈ ciclo n }
```

**Donde es consigna**, se extrae de los metadatos o del nombre del archivo:

| Base | Dónde está | Valores |
|---|---|---|
| Sandia | `_celdas_metadata.csv`, columna `temperature` | 15 / 25 / 35 °C |
| Tongji | nombre de archivo `CY25-05_1-#8.csv` | 25 / 35 / 45 °C |
| Ampère-Lyon | nombre de carpeta `agingdata_50degC` | 25 / 50 °C |
| HUST | documentación | 30 °C (fijo) |
| MIT-Stanford | medida, pero constante | 30 °C (fijo) |

```python
# Tongji
T = int(re.search(r"CY(\d+)", nombre).group(1))
# Ampère-Lyon
T = int(re.search(r"(\d+)degC", carpeta).group(1))
```

⚠️ **No mezcles consigna con medida en la misma columna.** Son cosas distintas: una es la condición
del ensayo, la otra la respuesta térmica de la celda. Usa dos columnas: `T_consigna` y `T_medida`.

---

## 4. Capacidades de carga y descarga

Integración de la corriente por trapecios:

```
Q_chg(n)  =  ∫ I(t) dt   para I > 0,   dividido por 3600  → Ah
Q_dchg(n) = |∫ I(t) dt|  para I < 0,   dividido por 3600  → Ah
```

```python
import numpy as np
g = df[df.ciclo == n].sort_values("t_s")
chg  = g[g.I > 0]
dchg = g[g.I < 0]
Q_chg  = np.trapezoid(chg.I,  chg.t_s)  / 3600.0
Q_dchg = abs(np.trapezoid(dchg.I, dchg.t_s)) / 3600.0
```

**Atajos donde ya viene dado:** Sandia (`ah_c`, `ah_d`) · MIT-Stanford (`Charge_Capacity`,
`Discharge_Capacity`, acumuladas → tomar el máximo del ciclo) · XJTU (`summary`) ·
Tongji (`Q charge/mA.h`, `Q discharge/mA.h`) · Ampère-Lyon (igual que MIT).

**HUST solo trae descarga** (`dq`); la de carga hay que integrarla con la fórmula de arriba.

---

## 5. Eficiencia coulómbica y energética

```
CE(n) = Q_dchg(n) / Q_chg(n) × 100          [%]

E_chg(n)  =  ∫ V(t)·I(t) dt  para I > 0,  / 3600   → Wh
E_dchg(n) = |∫ V(t)·I(t) dt| para I < 0,  / 3600   → Wh
EE(n) = E_dchg(n) / E_chg(n) × 100          [%]
```

```python
E_chg  = np.trapezoid(chg.V * chg.I, chg.t_s) / 3600.0
E_dchg = abs(np.trapezoid(dchg.V * dchg.I, dchg.t_s)) / 3600.0
CE = 100 * Q_dchg / Q_chg
EE = 100 * E_dchg / E_chg
```

**Sandia ya la trae** en `*__eficiencias.csv` (`ah_eff` culómbica, `e_eff` energética).

---

## 6. Profundidad de descarga (DoD)

```
DoD(n) = Q_dchg(n) / C_nom × 100            [%]
```

O por ventana de tensión, si el protocolo la define por SOC:

```
DoD = SOC_max − SOC_min
```

**Sandia ya lo trae** como `soc_min` y `soc_max` (0-100, 20-80, 40-60 %).
En las otras cinco sale ~constante, porque el protocolo no lo varía.

---

## 7. Número de ciclos acumulados

Directo en todas. Vale la pena añadir dos formas normalizadas:

```
n_norm(n)     = n / n_EOL                    fracción de vida consumida
RUL(n)        = n_EOL − n                    vida útil restante
```

`n_EOL` = primer ciclo donde `SoH ≤ 80 %`. **XJTU ya trae `vida_util_ciclos`** y
**HUST ya trae `vida_util_restante_ciclos`** en los CSV que generé.

---

## 8. Resistencia interna — DCIR

Se estima del salto de tensión en el escalón de corriente:

```
R_DC(n) = | V(t⁻) − V(t⁺) | / | I(t⁺) − I(t⁻) |          [Ω]
```

donde `t⁻` es justo antes del cambio de corriente y `t⁺` justo después.

```python
salto = g.I.diff().abs() > 0.05 * C_nom        # umbral del escalón
idx = g.index[salto]
R = (g.V.shift(1)[idx] - g.V[idx]).abs() / (g.I[idx] - g.I.shift(1)[idx]).abs()
R_ciclo = R.median()          # mediana: robusta frente a escalones mal muestreados
```

⚠️ **Tres avisos:**
- El DCIR **depende de la duración del pulso y del SOC**. Para comparar entre bases hay que
  estandarizar: mismo SOC y misma ventana temporal en todas
- **MIT-Stanford y Ampère-Lyon ya traen `Internal_Resistance` medida.** No la recalcules en esas dos,
  úsala directa — es más fiable que la estimación
- **En Sandia es imposible.** No hay corriente ni serie temporal

---

## Variable objetivo: SoH

```
SoH(n) = Q_dchg(n) / Q_dchg(ciclo inicial) × 100        [%]
```

Mejor usar la mediana de los primeros 5 ciclos como referencia, no el ciclo 1, que suele traer
transitorios de formación:

```python
Q_ref = df[df.ciclo <= 5].groupby("ciclo").Q_dchg.max().median()
SoH   = 100 * Q_dchg / Q_ref
```

Las 3 clases de segunda vida del anteproyecto salen de cortar el SoH:

```
SoH ≥ umbral_alto   → reutilizable
umbral_bajo ≤ SoH < umbral_alto  → uso condicionado
SoH < umbral_bajo   → reciclaje
```

Los umbrales son los que defines con el profe. Referencia habitual en literatura: 80 % y 60 %.

---

## Extra: features derivadas que valen la pena

Calculables en las 5 bases con serie temporal, y son las que mejor predicen en la literatura:

**Pendiente de degradación** en los primeros N ciclos — predictor simple y robusto:
```python
from numpy.polynomial import polynomial as P
pend = P.polyfit(ciclos[:100], soh[:100], 1)[1]
```

**ΔQ(V) de Severson et al.** — el mejor predictor publicado de vida útil. Diferencia entre las curvas
de capacidad-tensión de dos ciclos, y su varianza:
```
ΔQ(V) = Q_dchg,ciclo_100(V) − Q_dchg,ciclo_10(V)
feature = log10( var( ΔQ(V) ) )
```
Sale del paper del propio dataset de MIT-Stanford, así que está validada sobre esas celdas.

**Tiempo en CC frente a CV durante la carga** — crece con la degradación:
```python
t_cc = g[(g.I > 0) & (g.V < V_corte)].t_s.ptp()
t_cv = g[(g.I > 0) & (g.V >= V_corte)].t_s.ptp()
ratio_cv = t_cv / (t_cc + t_cv)
```
