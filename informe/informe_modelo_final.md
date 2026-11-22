# Modelo final de alerta anticipada de pérdidas regionales de maíz

**Proyecto:** predicción de años de pérdida severa de rendimiento a nivel regional, con información disponible antes de la cosecha.
**Datos:** CY-Bench (Kallenberg et al., 2026; Zenodo 17279151, v1.10). Maíz en Argentina, Brasil (Centro-Oeste) y Estados Unidos.
**Modelo final:** regresión logística sobre la humedad superficial del suelo (GLDAS) en la ventana de 40 a 90 días después de la siembra, calibrada por Platt y validada por año.

---

## 1. Resumen

Se desarrolló un modelo que estima la probabilidad de que un año sea **malo a nivel regional**, definido como aquel en que al menos el 20 % de los municipios de un país pierden más de 20 % de rendimiento respecto de la tendencia de años previos. El modelo usa solo información disponible hasta el día 90 después de la siembra.

Resultados principales (validación dejando afuera un año completo por vez, 62 pares país-año, 12 años malos):

- **AUC: 0,78 sin calibrar y 0,76 calibrado** (IC 95 % entre 0,62 y 0,89). Es el mejor de los cinco modelos probados. La probabilidad de que el AUC real sea menor a 0,5 es 0,1 %.
- **Señal estable entre cortes:** el AUC se mantiene entre 0,74 y 0,78 con el corte en 90 días, y entre 0,69 y 0,78 con cortes de 60 a 120 días.
- **Probabilidades calibradas:** el Brier baja de 0,189 a 0,138, y queda por debajo del azar (0,156). Ahora el número de probabilidad tiene sentido como riesgo, con la advertencia de la muestra chica.
- **Con umbral 0,2:** detecta 8 de 12 años malos, y la mitad de las alertas son reales. Con umbral 0,3, detecta 6 de 12 con solo 14 % de falsas alarmas. Es una herramienta para señalar años que merecen revisión, no para decidir de forma automática.

**Advertencia central:** el modelo tiene un nivel de precisión que sirve como alerta temprana, pero las probabilidades que entrega deben calibrarse antes de interpretarlas como porcentaje de riesgo, y el resultado debe validarse con años nuevos antes de usarlo en decisiones.

---

## 2. Datos

| Fuente | Contenido | Uso |
|---|---|---|
| CY-Bench, rendimiento | Rendimiento anual por municipio (t/ha), superficie cosechada | Objetivo (anomalía de rendimiento) |
| CY-Bench, calendario | Inicio y fin de temporada por municipio | Definir la temporada y el día de corte |
| CY-Bench, humedad del suelo (GLDAS) | Humedad superficial (ssm) y de raíz (rsm) diaria | Predictor principal |
| CY-Bench, clima (AgERA5) | Precipitación diaria | Predictor de comparación |

**Cobertura:** 2003 a 2023 para humedad; 2001 a 2023 para clima. Municipios: 466 en Brasil (estados MS, MT, GO), 318 en Argentina y 2.173 en Estados Unidos (condados con datos completos).

**Muestra final del modelo:** 62 pares país-año, con 12 años malos (19 %).

---

## 3. Definición del objetivo

- **Pérdida severa** (municipio-safra): rendimiento más de 20 % por debajo de la tendencia lineal del municipio, ajustada solo con las safras anteriores (mínimo tres).
- **Año malo** (país-año): al menos 20 % de los municipios del país con pérdida severa.

Esta definición evita usar información futura para calcular el objetivo. Se probaron umbrales de 15 a 30 % y el resultado se mantiene (AUC entre 0,67 y 0,79 en la versión regional de humedad).

---

## 4. Feature engineering

- **Corte temporal:** todas las variables de clima se calculan hasta el día 90 después de la siembra (o 60, 75 y 120 para sensibilidad). Ninguna variable usa datos posteriores al corte.
- **Humedad superficial y de raíz:** promedio de la ventana 40–90 días después de la siembra.
- **Lluvia y días secos:** suma y conteo hasta el corte.
- **Centrado por país:** cada variable se resta del promedio de su país y se estandariza dentro del país. Así un país más lluvioso en general no se confunde con un año húmedo.
- **Agregación regional:** promedio de los municipios del país en cada año.

**Matriz de correlación:** la humedad superficial y la de raíz están fuertemente correlacionadas entre sí, y ambas con la lluvia. Por eso el modelo final usa una sola variable de humedad y no combina variables que aportan lo mismo.

---

## 5. Modelos comparados y elección

| Modelo | AUC | PR-AUC | Brier | Precisión | Recall | F1 | Exactitud |
|---|---|---|---|---|---|---|---|
| Lluvia | 0,743 | 0,495 | 0,202 | 0,360 | 0,750 | 0,486 | 0,694 |
| **Humedad superficial** | **0,777** | 0,465 | **0,189** | 0,400 | 0,667 | 0,500 | 0,742 |
| Humedad de raíz | 0,762 | 0,417 | 0,197 | 0,364 | 0,667 | 0,471 | 0,710 |
| Lluvia + días secos | 0,720 | 0,486 | 0,208 | 0,375 | 0,750 | 0,500 | 0,710 |
| Lluvia + humedad superficial | 0,755 | 0,518 | 0,193 | 0,381 | 0,667 | 0,485 | 0,726 |
| Azar (referencia) | 0,500 | 0,194 | — | — | — | — | — |

**Por qué se eligió la humedad superficial:** es la variable con mejor AUC y mejor Brier, y es una sola variable, lo que da un modelo más simple y menos propenso a sobreajuste con 12 años malos.

**Advertencia de selección:** esta elección se hizo después de ver los resultados sobre los mismos años. Eso infla levemente las métricas. La estimación más honesta de su desempeño es la que resulta del bootstrap por año (sección 6), no el valor puntual.

---

## 6. Calibración e incertidumbre

**Calibración:** las probabilidades del modelo sin calibrar no corresponden a frecuencias reales. Se aplicó calibración de Platt sin fuga de información: para cada año evaluado, el modelo base y la calibración se ajustan solo con los demás años, y la calibración usa predicciones internas obtenidas con validación por año.

**Intervalos de confianza:** bootstrap por año (2.000 repeticiones), remuestreando años completos porque las observaciones de un mismo año no son independientes.

| Métrica | Valor | IC 95 % |
|---|---|---|
| AUC sin calibrar | 0,777 | — |
| AUC calibrado | 0,755 | [0,615; 0,887] |
| Brier sin calibrar | 0,189 | — |
| Brier calibrado | 0,138 | [0,089; 0,191] |
| Brier del azar | 0,156 | — |

**Lectura:** el AUC calibrado baja un poco (de 0,777 a 0,755) porque la calibración se ajusta año por año, y al juntar las predicciones el orden de riesgo cambia levemente. Ese costo es chico. La probabilidad de que el AUC real sea menor a 0,5 es 0,1 %, así que la señal es distinguible del azar, aunque el intervalo es amplio.

**Lectura:** el límite inferior del IC del AUC (0,615) queda por encima de 0,5, así que la señal es distinguible del azar con esta muestra. El intervalo es amplio, por lo que los resultados son provisionales.

---

## 7. Umbral de alerta

El umbral decide cuántas alertas se emiten y cuál es el costo de cada error. La elección depende de la decisión que se tome con la alerta:

| Umbral | Alertas | Años malos detectados | Alertas correctas | Falsas alarmas |
|---|---|---|---|---|
| 0,2 | 20 | 8 de 12 (67 %) | 40 % | 24 % |
| 0,3 | 13 | 6 de 12 (50 %) | 46 % | 14 % |
| 0,4 | 8 | 4 de 12 (33 %) | 50 % | 8 % |
| 0,5 | 5 | 2 de 12 (17 %) | 40 % | 6 % |
| 0,6 | 2 | 1 de 12 (8 %) | 50 % | 2 % |

Con probabilidades calibradas, el umbral 0,5 deja pasar la mayoría de los años malos. Por eso el equilibrio está entre 0,2 y 0,3:

- **Alerta temprana** (no detectar un año malo es más costoso): umbral **0,2**.
- **Filtro de revisión** (importa no saturar con falsas alarmas): umbral **0,3**.
- Umbrales de 0,4 o más solo si una falsa alarma es muy costosa.

Estos umbrales se eligieron sobre los mismos años con los que se evaluó el modelo, así que el desempeño con años nuevos será algo peor. La decisión final depende de cuánto cuesta cada tipo de error, y la toma quien use el sistema.

---

## 8. Limitaciones

**Estadísticas**
1. **Pocos años independientes.** Son 21 años, y los tres países comparten los mismos años. Con 12 años malos, cualquier métrica tiene un intervalo amplio: un AUC de 0,78 puede quedar entre aproximadamente 0,6 y 0,9.
2. **Selección del modelo sobre los mismos datos.** Se probaron cinco modelos y se eligió el mejor con los mismos años. Eso infla el resultado. No existe un conjunto de prueba independiente.
3. **Calibración con pocos casos.** Con 12 años malos, la curva de calibración es orientativa, y el Platt puede ser inestable.
4. **Umbral elegido sobre los mismos datos.** La tabla de umbrales no tiene validación externa.

**Datos**
5. **Humedad del suelo de un modelo, no de medición.** GLDAS es un modelo alimentado en parte por precipitación. La señal de humedad es en buena medida la de la lluvia, y eso se confirmó en la comparación: la lluvia sola alcanza AUC de 0,74 y la humedad, 0,78, una diferencia que con esta muestra no es significativa.
6. **Rendimiento municipal promediado.** La estadística municipal mezcla lotes con manejo, suelo y tecnología distintos, y el promedio puede ocultar sequías parciales.
7. **Diferencias de calidad entre países.** Las estadísticas de rendimiento y el número de unidades varían mucho: Estados Unidos aporta 2.173 condados, Argentina 318 y Brasil 466. Eso pesa en el promedio regional, que se calcula igual para todos.
8. **Maíz de dos safras en Brasil.** El calendario no separa la safra de verano de la safrinha, así que algunos municipios mezclan ciclos con respuestas distintas.
9. **Ventanas aproximadas.** El calendario trae inicio y fin de temporada, no fechas reales de siembra ni de floración. El día 90 es una aproximación de la etapa sensible.

**Modelo**
10. **Es retrospectivo en su construcción.** El modelo se validó con años pasados, sin predecir un año nuevo. No hay todavía una prueba de pronóstico real.
11. **Una sola variable predictora.** Aunque es simple, deja fuera otros factores: manejo, variedad, plagas, heladas y precios.
12. **Sin control de heladas, granizo ni plagas.** El objetivo mezcla las causas de pérdida, y el modelo solo puede captar la parte que se relaciona con la humedad.
13. **Probabilidades que deben calibrarse.** Sin calibración, el número de probabilidad no corresponde a un porcentaje de riesgo.

**Alcance**
14. **Escala regional, no local.** La señal local dentro de cada municipio es de alrededor de 0,6 (con tres países), y no alcanza para decidir a nivel de lote o municipio.
15. **Costo de la calibración sobre el orden.** Calibrar por año baja el AUC de 0,777 a 0,755. Es un costo chico, pero hay que reportarlo.
16. **Tres países, dos cultivos de referencia.** Solo se probó maíz. Soja no tiene un análisis equivalente con datos comparables.

---

## 9. Cosas a mejorar

**Datos (prioridad alta)**
1. **Datos de años nuevos.** Probar el modelo con 2024 y 2025 cuando estén disponibles, sin tocar el modelo. Es la única prueba que da una estimación honesta del desempeño real.
2. **Rendimiento a nivel de lote o productor**, con fechas reales de siembra y cosecha. Permitiría separar sequía de otras causas.
3. **Fechas fenológicas observadas** (emergencia, floración, llenado de grano), en lugar de la ventana fija de 90 días.
4. **Humedad del suelo medida en campo**, o un producto distinto a GLDAS, para comprobar si la señal de humedad aporta algo propio frente a la lluvia.
5. **Causas de pérdida registradas** (sequía, helada, granizo, plaga), para entrenar el modelo solo con pérdidas por sequía.

**Método (prioridad media)**
6. **Validación con un conjunto de prueba reservado**, separado desde el principio, y no usado para elegir el modelo.
7. **Más países y años.** Argentina, Brasil y Estados Unidos tienen tendencias climáticas distintas, pero solo son tres. Sumar países con otro régimen de lluvias (India, por ejemplo) daría más años independientes.
8. **Separar la safra de verano y la de safrinha** en Brasil.
9. **Probar modelos con más variables**, con regularización fuerte, una vez que haya más años.
10. **Calibración con más datos,** por ejemplo con regresión isotónica, cuando haya más años malos.

**Operación (prioridad media)**
11. **Definir el umbral con quien usa la alerta**, según el costo de cada error.
12. **Actualizar el modelo cada temporada** con los datos nuevos, y registrar cada alerta con su resultado para medir el desempeño en la práctica.

---

## 10. Conclusión

Existe una señal regional real que permite anticipar años malos de maíz antes de la cosecha. El modelo final, basado en la humedad superficial del suelo hasta el día 90 después de la siembra, alcanza un AUC calibrado de 0,76 (IC 95 % entre 0,62 y 0,89) y se mantiene estable entre cortes de 60 a 120 días. Con umbral 0,2, detecta 8 de cada 12 años malos y la mitad de las alertas son reales.

El resultado es suficiente para **ordenar años por riesgo y señalar cuáles merecen revisión**. No es suficiente para tomar decisiones automáticas ni para dar probabilidades confiables sin calibración y sin validación con años nuevos.

Lo que se necesita para pasar de un resultado de investigación a una herramienta operativa es, sobre todo, **datos de años nuevos** y **rendimiento a nivel de lote con fechas reales**. Con esos dos elementos, el modelo podría validarse de forma independiente y ajustarse a decisiones concretas.

---

## Anexos

**Cuadernos**
- `alerta_anticipada.ipynb`: construcción de la tabla regional, modelos comparados, matrices de confusión, curvas ROC y precisión-recall, calibración, sensibilidad al corte y análisis de error.
- `modelo_final_alerta.ipynb`: calibración sin fuga, bootstrap por año, umbrales y predicciones finales.

**Archivos generados**
- `tabla_regional_corte90.csv`: tabla regional usada por el modelo final.
- `predicciones_modelo_final.csv`: probabilidades calibradas por país y año.

**Referencias**
- Kallenberg, M., Paudel, D., et al. (2026). CY-Bench: a comprehensive benchmark dataset for subnational crop yield forecasting. *Earth System Science Data*, 18.
- Zenodo, CY-Bench versión 1.10. https://doi.org/10.5281/zenodo.17279151
- Rodell, M., et al. (2004). The Global Land Data Assimilation System. *Bulletin of the American Meteorological Society*, 85(3), 381–394.
- Boogaard, H., et al. (2022). Agrometeorological indicators from 1979 to present derived from reanalysis (AgERA5). Copernicus Climate Change Service.
