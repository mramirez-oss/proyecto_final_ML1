# Modelos utilizados para responder a las preguntas de investigación

Los modelos se organizan en dos problemas: **regresión del rendimiento** (kg/ha por condado y año) y **clasificación de pérdida severa** (años malos a nivel regional y categorías de rendimiento a nivel condado).

---

## 1. Modelos de referencia (baseline)

Todo modelo se compara contra estas líneas base. Si un modelo no las supera, no aporta.

| Baseline | Qué hace | Para qué sirve |
|---|---|---|
| **Tendencia** | Rendimiento esperado = recta de años previos del condado (mínimo 3 años) | Es el piso de comparación para regresión. Mide cuánto aporta algo por encima de la historia del condado. |
| **Base (anomalía del año anterior)** | Ridge con una sola variable: la anomalía del año anterior, sin clima | Mide cuánto aporta el clima por encima de la persistencia del condado. |
| **Moda de train** | Predice siempre la categoría más frecuente del entrenamiento | Línea base para clasificación de categorías. |
| **Siempre "normal"** | Predice la categoría normal en todos los casos | Línea base de referencia; con clases desbalanceadas, puede tener exactitud alta sin ser útil. |
| **Azar** | AUC de 0,5, Brier de la tasa base | Referencia para la clasificación de alerta. |

---

## 2. Modelos entrenados

### 2.1 Regresión del rendimiento (condados)

**Ridge (con y sin clima).** Regresión lineal con penalización L2. El parámetro de penalización (alfa) se elige por validación cruzada temporal.
- *Justificación:* con pocas filas por condado y variables correlacionadas (lluvia, días secos, humedad), la penalización evita coeficientes inestables. Es un modelo lineal interpretable.

**Gradient boosting (GB) con clima.** Árboles de decisión secuenciales, cada uno corrige el error del anterior. Hiperparámetros: número de árboles, profundidad máxima (1 o 2), tasa de aprendizaje y hojas mínimas.
- *Justificación:* captura relaciones no lineales entre clima y anomalía (por ejemplo, umbrales de sequía) sin tener que definirlas a mano. La profundidad se limita porque, con pocas filas, árboles profundos memorizan el entrenamiento (en la prueba inicial llegaron a R² = 1,0 en train).

**Apilamiento (StackingRegressor).** Combina tres modelos base (Ridge, GB y ExtraTrees) con un meta-modelo lineal de pesos no negativos. Las predicciones de entrenamiento del meta-modelo salen de validación cruzada por año.
- *Justificación:* prueba si la combinación de modelos distintos mejora a cada uno por separado. Los pesos no negativos evitan que el meta-modelo invierta el signo de una predicción.

**Cascada.** Dos etapas: Ridge con clima predice la anomalía; GB predice el error de esa primera etapa.
- *Justificación:* separa la parte lineal del clima de la parte no lineal que queda. La primera etapa usa validación cruzada por año para evitar fuga de información.

**Extra Trees.** Solo como modelo base del apilamiento.
- *Justificación:* aporta diversidad frente a GB sin el mismo riesgo de sobreajuste.

**No se usaron:** redes neuronales, SVM, Random Forest como modelo final ni XGBoost. Con pocos años independientes (21 por país), la ganancia esperable de esos modelos es chica frente al riesgo de sobreajuste, y el GB con profundidad limitada ya cumple el rol de modelo no lineal.

### 2.2 Clasificación de pérdida severa (regional)

**Regresión logística balanceada.** Predice la probabilidad de un año malo (al menos 20 % de municipios con pérdida severa). Pesos balanceados por clase.
- *Justificación:* es el modelo más simple que devuelve probabilidades, y con 12 años malos un modelo más complejo no es estable. Se comparó con cinco variantes (lluvia, humedad superficial, humedad de raíz, lluvia con días secos, lluvia con humedad).

**Calibración de Platt.** Regresión logística sobre la salida logit del modelo base, para que las probabilidades representen frecuencias reales.
- *Justificación:* sin calibración, el número no corresponde a un porcentaje de riesgo. Platt es estable con pocos casos; la isotónica necesita más datos.

### 2.3 Clasificación en categorías (condados)

**Regresión logística multinomial balanceada.** Clasifica en severa, baja, normal, positiva o buena, a partir de clima e historia.
- *Justificación:* permite estimar la probabilidad de severa directamente, que es lo que se usa para alerta.

**Gradient boosting convertido a categorías.** El modelo de regresión de anomalía se convierte a categorías con los mismos cortes.
- *Justificación:* compara si conviene entrenar directamente como clasificador o predecir el valor continuo y después categorizar.

---

## 3. Estrategia de validación

### 3.1 Partición temporal (principal)

| Partición | Años | Uso |
|---|---|---|
| Train | hasta 2014 | Ajuste de modelos y búsqueda de hiperparámetros |
| Validación | 2015–2018 | Comparación de modelos y elección de umbrales |
| Test | 2019–2023 | Evaluación final, una sola vez |

Ningún año aparece en dos particiones. Es la validación que se reporta como resultado principal.

### 3.2 Validación cruzada temporal (dentro de train)

Para elegir hiperparámetros se usa `TimeSeriesSplit` (4 pliegues), que respeta el orden de los años: cada pliegue entrena con años anteriores y predice años posteriores.

### 3.3 Validación cruzada por año (modelos de alerta y apilamiento)

Para la clasificación regional y el meta-modelo, cada año se deja afuera completo (`LeaveOneGroupOut` o `GroupKFold` por año). Así un año nunca se predice con datos de ese mismo año.

### 3.4 Validación agrupada por condado (prueba adicional)

`GroupKFold` por condado (5 pliegues). Mide si el modelo generaliza a condados que no vio durante el entrenamiento. **Es optimista**, porque los condados comparten años con el entrenamiento, así que se reporta como referencia y no como resultado principal.

### 3.5 Incertidumbre

- **Bootstrap por año** (2.000 repeticiones) para el intervalo del AUC. Se remuestrean años completos, porque las observaciones dentro de un año no son independientes.
- **Umbral de alerta** fijado en validación y aplicado una sola vez a test.

---

## 4. Métricas

| Problema | Métricas |
|---|---|
| Regresión | R² sobre rendimiento (kg/ha), MAE, RMSE, sesgo medio |
| Alerta (binaria) | AUC, PR-AUC, Brier, precisión, recall, F1 |
| Categorías | Exactitud balanceada, F1 macro, error ordinal, recall de severa, AUC de severa |

La exactitud sola no se usa para categorías, porque la línea base "siempre normal" la infla.

---

## 5. Resumen de la elección

- **Regresión:** tendencia y base como piso; Ridge y GB como modelos principales; apilamiento y cascada como pruebas de si la combinación aporta algo.
- **Alerta:** logística balanceada con calibración de Platt, porque es estable con pocos años malos y devuelve probabilidades.
- **Validación:** temporal como principal; por año para alerta; por condado como prueba adicional y optimista.
- **Modelos descartados:** redes neuronales, SVM, Random Forest y XGBoost, por el riesgo de sobreajuste con 21 años independientes. Podrían reconsiderarse con más años o más países.
