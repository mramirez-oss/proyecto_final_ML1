# Métricas utilizadas y comparación con trabajos de referencia

## 1. Métricas elegidas

| Problema | Métrica | Por qué se usa |
|---|---|---|
| Regresión (rendimiento) | **R²** sobre kg/ha | Mide cuánto de la variación del rendimiento explica el modelo, frente a la tendencia. Es la métrica de referencia en la literatura de rendimiento. |
| Regresión | **MAE** (kg/ha) | Error medio en unidades reales. Es fácil de interpretar para un productor. |
| Regresión | **RMSE** (kg/ha) | Penaliza más los errores grandes, que son justamente las pérdidas severas. |
| Regresión | **Sesgo medio** (kg/ha) | Detecta si el modelo sobrestima o subestima de forma sistemática. |
| Alerta binaria (año malo) | **AUC** | Mide si el modelo ordena bien los años malos frente a los normales, sin depender de un umbral. Es robusta a clases desbalanceadas. |
| Alerta binaria | **PR-AUC** | Más informativa que el AUC cuando el evento es raro. Se compara contra la tasa base. |
| Alerta binaria | **Brier** | Mide la calidad de las probabilidades. Si es peor que predecir la tasa base, el modelo no sirve como riesgo. |
| Alerta binaria | **Recall** y **precisión** | Recall mide cuántos años malos se detectan; precisión, cuántas alertas son correctas. Se reportan juntas porque el costo de cada error depende de la decisión. |
| Categorías | **Exactitud balanceada** y **F1 macro** | La exactitud sola engaña cuando la mayoría de los años son normales. |
| Categorías | **Error ordinal** | Confundir "severa" con "baja" no cuesta lo mismo que confundirla con "buena". |
| Categorías | **Recall de severa** y **AUC de severa** | Es la categoría que importa para alerta. |

**Métricas descartadas:** exactitud simple en categorías (la línea base "siempre normal" la infla) y R² de un solo año (demasiado inestable).

---

## 2. Resultados por modelo

### 2.1 Regresión de rendimiento, test 2019–2023

| Modelo | Brasil R² | Brasil MAE | Argentina R² | Argentina MAE | EE. UU. R² | EE. UU. MAE | EE. UU. RMSE |
|---|---|---|---|---|---|---|---|
| Tendencia | 0,127 | — | −0,013 | — | 0,653 | 1.060 | 1.386 |
| Base (anomalía año anterior) | 0,285 | — | 0,008 | — | 0,651 | 1.057 | 1.388 |
| Ridge + clima | 0,285 | — | 0,132 | — | 0,642 | 1.078 | 1.406 |
| GB + clima | 0,259 | 897 | 0,333 | 1.155 | 0,653 | 1.042 | 1.385 |
| Apilado | 0,278 | — | 0,238 | — | 0,661 | 1.030 | 1.370 |
| Cascada | 0,297 | — | 0,122 | — | 0,659 | 1.035 | 1.374 |

*Brasil y Argentina: MAE de tendencia, base y ridge no se reportó en los cuadernos.* El RMSE de Brasil y Argentina no se reportó.

### 2.2 Validación agrupada por condado (R²)

| Modelo | Brasil | Argentina | EE. UU. |
|---|---|---|---|
| Tendencia | 0,521 | 0,513 | 0,590 |
| GB + clima | 0,630 | 0,687 | 0,671 |

### 2.3 Sesgo medio en test (kg/ha)

| País | Sesgo |
|---|---|
| Brasil | −155 |
| Argentina | +78 |
| EE. UU. | −202 |

### 2.4 Alerta de año malo (regional)

Estados Unidos, humedad superficial, validación dejando afuera un año por vez, 62 pares país-año, 12 años malos:

| Métrica | Valor |
|---|---|
| AUC sin calibrar | 0,777 |
| AUC calibrado | 0,755 (IC 95 %: 0,615–0,887) |
| Brier calibrado | 0,138 (azar: 0,156) |
| Recall con umbral 0,2 | 8 de 12 años malos |
| Precisión con umbral 0,2 | 0,40 |

### 2.5 Categorías de rendimiento (condados, test)

| Modelo | Exactitud balanceada | F1 macro | Error ordinal | Recall severa | AUC severa |
|---|---|---|---|---|---|
| Logística multinomial (EE. UU.) | 0,321 | 0,241 | 1,269 | 0,411 | 0,650 |
| GB → categorías (EE. UU.) | 0,234 | 0,221 | 0,615 | 0,038 | 0,616 |
| Línea base: moda de train | 0,200 | 0,144 | 0,606 | 0,000 | — |

Brasil y Argentina: logística con recall de severa de 0,238 (Brasil, AUC 0,678) y 0,808 (Argentina, AUC 0,849).

---

## 3. Comparación con trabajos de referencia

| Estudio | Cultivo y ámbito | Métrica reportada | Valor de referencia | Nuestro resultado | Comparable |
|---|---|---|---|---|---|
| **CY-Bench** (Kallenberg et al., 2026, ESSD 18, 3997–4018), resultados de modelos base publicados en la respuesta a revisores | Maíz, China (condados) | NRMSE y R² | NRMSE 8,78; R² 0,81 | R² de test 0,26 (Brasil), 0,33 (Argentina), 0,65 (EE. UU.) | Parcial. El NRMSE de CY-Bench no tiene definición explícita en el texto citado. Las unidades de evaluación pueden diferir. |
| **CY-Bench**, mismo estudio | Maíz, Dinamarca | R² | Muy negativo (sin valor exacto citado) | — | Muestra que el benchmark tiene resultados muy desiguales entre países. |
| **Estudio de soja nacional, Brasil** (arXiv 2609.38447) | Soja, Brasil (nacional, fin de temporada) | rRMSE; RMSE | rRMSE 5,3 %; RMSE 149 kg/ha | No comparable: nivel nacional, no condado | No comparable. Nivel de agregación distinto. |
| **Benchmark de soja, Brasil** citado en el mismo artículo | Soja, Brasil | RMSE; R² | RMSE 385,8 kg/ha; R² 0,55 | No hay soja en nuestros datos finales | No comparable: otro cultivo. |
| **Predicción en temporada, Paraná** (ISPRS 2023) | Soja, municipios de Paraná, con NDVI, EVI, temperatura de superficie y lluvia CHIRPS | R²; RMSE | R² 0,693; RMSE 585 kg/ha | Soja, no comparable. Nuestro maíz de condados: RMSE 1.385 kg/ha en EE. UU. | Parcial: distinto cultivo y distinta región. Se usa para ver el orden de magnitud. |
| **SustainBench** (arXiv 2111.04724), predicción de rendimiento por condado | Maíz, EE. UU., Argentina y Brasil, con histogramas espectrales MODIS | RMSE (t/ha) | 0,62 en Argentina; 0,42 en Brasil | Nuestro MAE: 1,15 t/ha en Argentina; 0,90 t/ha en Brasil; 1,04 t/ha en EE. UU. | Parcial. Usan una partición 60-20-20 que puede no ser temporal, y su RMSE no es nuestro MAE. |
| **Maíz simulado** (arXiv 1908.06746) | Maíz, datos simulados | R² | RF 0,44; XGBoost 0,48 | 0,65 en EE. UU. | No comparable: datos simulados y pre-siembra. |

---

## 4. Lectura de la comparación

- **Los valores absolutos no son comparables entre estudios.** Cambian el cultivo, la región, el nivel de agregación, la partición y la métrica. Usar R² de otro estudio como meta directa puede llevar a conclusiones falsas.
- **Frente a SustainBench**, nuestros errores en Brasil y Argentina son más grandes (0,90 y 1,15 t/ha de MAE, frente a 0,42 y 0,62 t/ha de RMSE). La diferencia viene en buena parte del protocolo: nuestro test es temporal y de cinco años, y el de SustainBench puede ser aleatorio. No significa que nuestros modelos sean peores en igualdad de condiciones.
- **Frente a CY-Bench**, el R² de nuestros modelos en test es menor en Brasil y Argentina. Pero CY-Bench no publica una partición temporal de cinco años en el texto citado, así que tampoco es una comparación directa.
- **Nuestro aporte del clima sobre la tendencia** es el número más defendible. Es comparable dentro del propio trabajo: en EE. UU. es cero en test, en Argentina es +0,33 con GB, y en Brasil es +0,16 pero se explica por la persistencia de la anomalía, no por el clima.
- **En alerta**, el AUC de 0,75 a 0,78 es comparable en orden de magnitud a los modelos de referencia de clasificación de eventos extremos, pero no encontré en la búsqueda un trabajo que reporte exactamente esta tarea (años malos regionales con validación por año).

---

