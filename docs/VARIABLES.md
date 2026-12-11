# Variables del anteproyecto vs. las 6 bases y el ciclador de la UCN

Fuente: `Anteproyecto_FelipeRojoCortes.pdf` — sección *Parámetros operacionales de ciclado*.
Fecha: 28-09-2026

> **Nivel de agregación:** el anteproyecto define las variables **por ciclo**, no por muestra
> ("voltajes de celda máximo, mínimo y medio **por ciclo**"). Eso significa que la unidad de análisis
> es el ciclo de una celda, y las series temporales crudas son solo el insumo del que se agregan.

---

## Los 8 parámetros definidos

1. Voltajes de celda [V] — máximo, mínimo y medio por ciclo
2. Corrientes y regímenes de ciclado [A]
3. Perfiles de temperatura [°C] — máxima y media
4. Capacidades de carga y descarga [Ah]
5. Eficiencia coulómbica [%]
6. Profundidad de descarga (DoD) [%]
7. Número de ciclos acumulados
8. Resistencia interna [Ω]

**Controles:** química del cátodo · repositorio de procedencia

**Objetivos:** SoH como regresión (RMSE, MAE, R²) · destino de segunda vida como clasificación de
**3 clases** — reutilizable / uso condicionado / reciclaje (Accuracy, F1, Precision, Recall, ROC-AUC)

---

## Tabla de disponibilidad

| # | Parámetro | Neware UCN | Sandia | MIT-Stanford | HUST | XJTU | Tongji | Ampère-Lyon |
|---|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1 | Voltaje máx/mín/medio | 🔧 | ✅ **hecho** | 🔧 | 🔧 | ✅ medio | 🔧 | 🔧 |
| 2 | Corriente y régimen | ✅ | ⚠️ solo régimen | ✅ | ✅ | ✅ | ✅ | ✅ |
| 3 | Temperatura | ❌ | ⚠️ consigna | ⚠️ fija 30 °C | ⚠️ fija 30 °C | ✅ **medida** | ⚠️ consigna | ⚠️ consigna |
| 4 | Capacidad chg/dchg | ✅ | ✅ | ✅ | ⚠️ solo dchg | ✅ | ✅ | ✅ |
| 5 | Eficiencia coulómbica | ✅ | ✅ **hecha** | 🔧 | 🔧 | 🔧 | 🔧 | 🔧 |
| 6 | DoD | 🔧 | ✅ **varía** | ⚠️ fijo | ⚠️ fijo | ⚠️ fijo | ⚠️ fijo | ⚠️ fijo |
| 7 | N.º de ciclos | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 8 | Resistencia interna | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ✅ |
| | **Cubre** | **6/8** | **6/8** | **6/8** | **5/8** | **6/8** | **6/8** | **7/8** |

✅ está · 🔧 se calcula de la serie · ⚠️ existe pero no varía, o es consigna y no medida · ❌ no existe

---

## Lo que dice la tabla

**Ninguna base sola cubre los 8.** Ampère-Lyon es la más completa (7 de 8) y Sandia la que trae más
cosas ya calculadas.

**El problema no es que falten variables, es que algunas no varían.** Una variable constante no aporta
información al modelo:

| Parámetro | Dónde varía de verdad |
|---|---|
| **Temperatura** | Sandia 15/25/35 °C · Tongji 25/35/45 °C · Ampère-Lyon 25/50 °C. En MIT-Stanford y HUST **todas las celdas están a 30 °C**, así que ahí la temperatura es una constante, no un predictor |
| **DoD** | **Solo Sandia** (0-100, 20-80, 40-60 %). En las demás es fijo |
| **Régimen / C-rate** | Sandia 0,5-3C · MIT 72 políticas de carga · HUST 77 perfiles · XJTU 6 protocolos |
| **Resistencia interna** | Solo MIT-Stanford y Ampère-Lyon la miden |

**Sandia es la única que cruza temperatura × DoD × C-rate** y además tiene **las dos químicas bajo el
mismo protocolo** (32 NMC + 30 LFP). Es tu control limpio para separar el efecto de la química del
efecto del laboratorio. Su límite: no entrega serie temporal ni corriente ni resistencia interna,
solo agregados por ciclo — que es justo el nivel que pide tu anteproyecto.

**Combinación que cubre los 8:** Sandia (DoD, temperatura, ambas químicas, eficiencia y voltajes ya
calculados) + Ampère-Lyon (resistencia interna, segunda vida real) + XJTU (NCM con temperatura medida).

---

## ⚠️ El conflicto con tu ciclador

Tu Neware **no mide temperatura ni resistencia interna** — los parámetros 3 y 8 de tu propia lista.

Eso obliga a decidir algo, y conviene resolverlo con el profe antes de entrenar:

- **Si los modelos solo se evalúan sobre repositorios públicos**, no hay problema: usas los 8 y las
  celdas de la UCN quedan como demostración cualitativa
- **Si los modelos tienen que aplicarse a las celdas de la UCN**, entonces 3 y 8 no pueden ser
  predictores, porque nunca vas a tener esas columnas en tus propias mediciones

La salida intermedia es entrenar **dos configuraciones** y compararlas: una con los 8 parámetros y otra
restringida a los 6 que tu ciclador sí produce. La diferencia de rendimiento entre ambas es en sí misma
un resultado publicable — cuantifica cuánto se pierde por no medir temperatura ni resistencia interna.
Encaja además con el análisis de ablación que ya trae el notebook de Víctor Flores.

---

## ⚠️ Fuga del target

El parámetro 4 (capacidad de carga/descarga) es también el origen del SoH, que es tu variable objetivo
de regresión. No puede ser predictor y target a la vez.

Tu anteproyecto ya resuelve la mitad del problema al exigir **partición estricta por celda completa**
con validación cruzada agrupada — eso evita la fuga entre celdas. Falta la separación temporal:
**features de ciclos tempranos, target de ciclos tardíos.**

Lo mismo vale para la clasificación: si las 3 clases se derivan de rangos de SoH, y el SoH sale de la
capacidad, entonces la capacidad del ciclo actual no puede entrar como feature.

---

## Resumen para anotar

- Son **8 parámetros**, definidos **por ciclo**, no por muestra
- **Ninguna base sola los cubre.** Ampère-Lyon llega a 7/8, el resto a 6/8
- **Lo escaso no es el dato, es la variación:** DoD solo varía en Sandia; la temperatura no varía en
  MIT-Stanford ni HUST; la resistencia interna solo existe en MIT-Stanford y Ampère-Lyon
- **Sandia es el control limpio:** única con NMC y LFP bajo el mismo protocolo, y única que cruza
  temperatura × DoD × C-rate
- **Tu Neware no mide 2 de tus 8.** Decidir con el profe si el modelo debe correr sobre tus celdas
- La partición por celda ya está bien definida en el anteproyecto; falta la separación temporal
