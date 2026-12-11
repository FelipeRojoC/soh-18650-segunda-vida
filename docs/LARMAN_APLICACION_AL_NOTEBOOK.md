# Larman (UML y Patrones, 2.ª ed.) aplicado al notebook

Contexto. El profesor Flores compartió el libro "por si llegara a necesitarlo", para metodología y términos. Aclaración de Felipe: el "software" del proyecto es el notebook `CP_FelipeRojo.ipynb`. La metodología principal sigue siendo CRISP-DM (con ETL y el ciclo de vida de ML). Larman aporta el lado de ingeniería de software del notebook.

Las páginas citadas son las impresas del libro, tomadas de su índice. El PDF es un escaneo, así que lo leí con OCR y puede haber errores de lectura en las citas textuales.

## 1. Lo que sí aplica (sin forzar nada)

| Idea del libro | Dónde está | Dónde se ve en el proyecto |
|---|---|---|
| Desarrollo iterativo con iteraciones cortas de duración fija; si una iteración no alcanza, se mueven tareas a la siguiente y no se corre la fecha | Cap. 2 (pp. 13-18); Cap. 36 (p. 539) | La carta Gantt semanal y los hitos H1 a H5. Sirve para justificar por qué el tramo definitivo se decide al final. |
| Abordar primero lo de alto riesgo y construir una base estable temprano | Cap. 2, buenas prácticas del UP | Cargar y unificar las seis fuentes antes de modelar; el codo (knee) se evalúa después. |
| Fases Inicio y Elaboración; en Inicio se decide si vale la pena una investigación seria, y se hacen prototipos de prueba de concepto | Cap. 4 (p. 33), Cap. 8 (p. 103) | La "fase 0" de comprensión y selección de fuentes. Sustenta la idea del profesor de que lectura y selección son parte de una etapa de comprensión. |
| Los artefactos son opcionales y valen por el pensamiento que hay detrás, no por el documento | Cap. 4 (p. 37) | Justifica un informe liviano y la bitácora como registro vivo. |
| Requisitos FURPS+ (funcional, usabilidad, fiabilidad, desempeño, soporte) y la Especificación Complementaria para lo no funcional | Cap. 5 (p. 40), Cap. 7 (p. 80) | Requisitos del pipeline: reproducible, con caché, con control de unidades, documentado para quien lo continúe. |
| Visión y Glosario como artefactos; el Glosario incluye unidades, rangos de valores y reglas de validación | Cap. 7 (pp. 87-96) | El glosario del informe y `VARIABLES.md` (unidades y rangos). El libro pide explícitamente cuidar las unidades, igual que la celda 16 (control de unidades). |
| "Una especificación fiable es casi un oxímoron": solo escribir, probar y recibir retroalimentación valida los requisitos | Cap. 7 (p. 96) | Respaldo para presentar las decisiones del 26-10 como "por validar". |
| Modelo del Dominio: visualizar los conceptos del problema (celda, ciclo, tramo, química, fuente) y sus relaciones | Cap. 10 a 12 (pp. 121-163) | Un diagrama simple de conceptos sería un buen apoyo para el marco teórico o el Anexo. |
| Programar probando primero, e implementar de lo menos acoplado a lo más acoplado | Cap. 20 (p. 291) | Las "Verificaciones 1 a 4" del notebook funcionan como pruebas; el orden de implementación (cargar → features → SoH → tramos → modelos) coincide con el de la sección 3. |

## 2. Principios de diseño que describen cómo está armado el notebook

| Principio | Definición resumida (libro) | Aplicación al notebook |
|---|---|---|
| Adaptador (GoF, p. 322) | Convertir la interfaz de un componente en otra estable, para componentes parecidos con interfaces distintas | Hay seis lectores distintos (`leer_tongji`, `leer_mit`, `leer_lyon_archivo`, `leer_hust`, `leer_xjtu`, `leer_uconn`, celda 7) que entregan una misma tabla con `COLS_SERIE`. Es el patrón más claro de todo el notebook. |
| Variaciones Protegidas (p. 313) | Identificar los puntos de variación o inestabilidad y poner una interfaz estable alrededor | Las diferencias entre fuentes (formato, DoD de Lyon al 70 %) quedan contenidas en los lectores; el resto del pipeline no cambia. |
| Alta Cohesión / Bajo Acoplamiento (Cap. 16, p. 201 en adelante) | Cada pieza hace una sola cosa bien delimitada; pocas dependencias entre piezas | Funciones separadas para leer, calcular variables por ciclo (`features_ciclo`), calcular SoH (`soh_celda`) y procesar con caché (`procesar_celda`). |
| Estrategia (GoF, p. 332) | Algoritmos intercambiables detrás de una misma interfaz | Random Forest y XGBoost se entrenan y evalúan con el mismo protocolo; se pueden intercambiar o agregar modelos. |
| Fabricación Pura (p. 308) | Una clase o función "inventada", sin correspondencia con el dominio, para sostener cohesión y bajo acoplamiento | La caché de celdas procesadas y `nombre_csv_celda` no son conceptos de baterías; existen para que el pipeline sea reproducible. |
| Separación Modelo-Vista (p. 440) | El dominio no debe depender de la presentación | Cálculo (funciones) separado de gráficos y verificaciones (celdas de visualización). |
| Arquitectura en capas (Cap. 30, p. 417) | Separar interfaz, lógica de aplicación y servicios técnicos | Tres capas naturales: datos y lectores, lógica de variables, SoH y tramos, y modelado y evaluación. |

## 3. Lo que no aplica y conviene no forzar

- Diagramas de clases, secuencia y colaboración en UML (Caps. 15 a 19): el notebook es procedural, no orientado a objetos.
- Casos de uso detallados (Caps. 6 y 25): el usuario del pipeline es un estudiante o investigador, no un sistema con muchos actores.
- Framework de persistencia con patrones (Cap. 34) y patrones de punto de venta (Proxy, Observador, Singleton): fuera del alcance.

## 4. Cómo usarlo en el informe (propuesta, sin tocar el Doc todavía)

1. Marco teórico (2.x): un párrafo breve que presente a Larman como referencia complementaria de ingeniería de software, subordinada a CRISP-DM.
2. Metodología (3.1): relacionar la fase 0 de comprensión con Inicio (Cap. 4) y el desarrollo por semanas con iteraciones cortas (Cap. 2).
3. Diseño del notebook (cap. IV): una tabla corta "principio → dónde se ve en el notebook" con Adaptador, Variaciones Protegidas, Alta Cohesión y Estrategia.
4. Glosario: agregar Adaptador, Iteración y Artefacto solo si se usan en el texto.
5. Referencias: Larman, C. (2003). *UML y Patrones: una introducción al análisis y diseño orientado a objetos y al proceso unificado* (2.ª ed.). Pearson Educación.

Pendiente de la confirmación de Felipe antes de editar el Doc. Si se aplica, se marcaría en el color que se acuerde (el rosado ya significa "informe técnico final").
