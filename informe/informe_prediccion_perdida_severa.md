# Predicción de pérdidas severas de rendimiento en cultivos del Centro-Oeste de Brasil

**Estado:** resultado negativo. Con los datos disponibles, el modelo no predice de forma confiable qué safra tendrá una pérdida severa en un municipio dado.

---

## 1. Objetivo

Estimar la probabilidad de una **pérdida severa** de rendimiento, definida como un rendimiento más de 20 % por debajo de la tendencia del municipio, calculada solo con las safras anteriores (mínimo tres). El objetivo es usar información climática y de vegetación disponible durante la temporada para anticipar esas pérdidas.

Se trabajó con dos cultivos:

- **Soja** en 82 municipios de GO, MT, MS y DF, con rendimiento del IBGE y datos del pipeline propio (clima INMET, suelo SoilGrids). Ver nota sobre la calidad de datos en la sección 4.
- **Maíz** en 466 municipios del Centro-Oeste, con CY-Bench (Kallenberg et al., 2026; Zenodo 17279151, versión 1.10), que incluye rendimiento subnacional, clima diario de AgERA5, NDVI y fPAR de MODIS/JRC.

---

## 2. Resultados principales

### 2.1 Soja

| Versión del análisis | Observaciones | Pérdidas severas | Resultado |
|---|---|---|---|
| Tendencia con datos futuros (versión inicial) | 705 | 37 | AUC 0,759 (optimista) |
| Selección anidada de variables (versión inicial) | 705 | 37 | AUC 0,694 |
| Tendencia solo con años previos (versión final) | 500 | 42 | AUC 0,712 (humedad y días secos) |
| Selección anidada (versión final) | 500 | 42 | AUC 0,745 |
| Humedad relativa sola (versión final) | 500 | 42 | AUC 0,683 |
| Regresión de la magnitud de la pérdida | 500 | — | Ningún modelo supera al baseline (RMSE 19,5 frente a 19,6 y 20,7) |

La versión inicial sobreestimaba el resultado porque la tendencia usaba años posteriores a la safra que se predecía. Por eso se toma como cifra de referencia la versión final: **AUC entre 0,68 y 0,75 con 42 eventos**. Es una señal moderada, con intervalos amplios por el tamaño de la muestra.

La humedad relativa perdió fuerza cuando la tendencia se calculó sin datos futuros. Esto sugiere que parte de la asociación inicial dependía de esa fuga de información.

### 2.2 Maíz (CY-Bench, Centro-Oeste)

**Temporada completa con calendario de cultivo** (muestra común de 10.233 observaciones, 466 municipios, 1.129 pérdidas severas):

| Modelo | AUC |
|---|---|
| Racha seca máxima, temporada completa | 0,578 |
| Racha seca máxima, ventana 40–90 días después de la siembra | 0,556 |
| Lluvia + racha seca, temporada completa | 0,612 |
| Lluvia + racha seca, ventana 40–90 días | 0,586 |

**Vegetación** (muestra de 9.891 observaciones con clima y vegetación completos):

| Variable | Entre municipios: AUC | Dentro de cada municipio: AUC |
|---|---|---|
| Clima (lluvia + racha seca) | 0,577 | — |
| NDVI medio, días 40–90 | 0,621 | — |
| NDVI en inicio de temporada (0–39 días) | — | 0,495 |
| NDVI en mitad de temporada (40–90 días) | — | 0,468 |
| NDVI en fin de temporada (91 en adelante) | — | 0,488 |
| fPAR en inicio de temporada | — | 0,523 |
| fPAR en mitad de temporada | — | 0,451 |
| fPAR en fin de temporada | — | 0,536 |

**Lectura:** entre municipios, el NDVI separa mejor las pérdidas que el clima (0,62 frente a 0,58). Pero esa diferencia viene de que los municipios con más verdor promedio tienen menos pérdidas, lo que probablemente refleja área, tecnología o suelo. **Dentro de cada municipio, comparando cada safra con las demás, ninguna variable supera 0,54**, en ninguna etapa de la temporada.

Un análisis temprano con temporada completa daba un AUC de 0,544 con siete variables, con coeficientes de signo contrario a la agronomía. La versión con calendario mejoró el AUC, pero la colinealidad entre variables (vapor de presión y temperatura, o días secos y radiación) hacía poco confiables los coeficientes.

### 2.3 Humedad del suelo (GLDAS, CY-Bench)

Última variable probada: humedad del suelo diaria de la zona de raíces (`rsm`) y superficial (`ssm`), de GLDAS, en la misma muestra de 9.329 observaciones.

| Modelo | AUC | Coeficiente |
|---|---|---|
| Clima (lluvia + racha seca), dentro de municipio | — | — |
| `rsm` media, dentro de municipio (con efecto de año) | 0,579 | −0,299 |
| `rsm` media, sin efecto común de año | 0,545 | −0,166 |
| `rsm` de temporada completa, sin efecto de año | 0,551 | −0,168 |
| `ssm` media, sin efecto de año | 0,547 | −0,175 |
| Lluvia sola, sin efecto de año | 0,509 | −0,094 |
| Lluvia + `rsm`, sin efecto de año | 0,513 | lluvia −0,034 / `rsm` −0,154 |

**Lectura:**
- El coeficiente de la humedad del suelo es negativo en todas las versiones: más humedad, menos pérdida severa. Es el signo agronómico esperado, y es la primera variable con ese signo que se mantiene dentro de cada municipio.
- El AUC inicial de 0,579 bajó a 0,545 al quitar el efecto común de cada safra. Parte de la señal venía de años de sequía que afectaron a muchos municipios a la vez. Esa parte es real, pero es regional, no local.
- Cuando se combinan lluvia y humedad, el coeficiente de la lluvia casi desaparece (−0,034) y el de la humedad se mantiene (−0,154). La humedad del suelo aporta información que la lluvia no capta.
- Aun así, el AUC local de 0,55 es muy cercano al azar. La señal existe, pero su tamaño no alcanza para una alerta confiable.
- GLDAS es un producto de modelo, alimentado en parte por precipitación. Esto explica que su señal se parezca a la de la lluvia, pero no que la reemplace.

### 2.4 Señal regional (Brasil Centro-Oeste + Argentina)

Se juntaron los dos países (14.932 observaciones, 784 municipios, 2003–2023). Cada año-país es una observación: se compara la humedad o la lluvia promedio del país con la proporción de municipios que perdieron rendimiento ese año.

**Señal local (dentro de municipio, sin efecto común de la safra):** AUC entre 0,55 y 0,56, con coeficientes negativos en los dos países. Es pequeña pero consistente.

**Señal regional (41 pares país-año):**

| Indicador | r con proporción de pérdidas | AUC (años malos ≥ 20 %) |
|---|---|---|
| Humedad superficial (GLDAS) | −0,53 | 0,787 |
| Humedad de raíz (GLDAS) | −0,38 | 0,748 |
| Lluvia de la temporada | −0,61 | 0,816 |
| Lluvia + humedad superficial | — | 0,839 |

La señal se mantiene al cambiar el umbral de año malo entre 15 % y 30 % (AUC entre 0,67 y 0,79).

**Lectura:** la lluvia predice los años malos igual o mejor que la humedad del suelo. La humedad no aporta un efecto propio medible: su diferencia con la lluvia (0,02 de AUC) es ruido con 10 años malos. Esto es esperable, porque GLDAS es un modelo alimentado en parte por precipitación. La conclusión es que existe una alerta regional asociada al clima, no una señal de humedad independiente.

**Limitaciones:** hay solo unos 21 años independientes, porque los dos países comparten años. La lluvia de este control suma toda la temporada, incluida la cosecha, así que no es una alerta utilizable en tiempo real. Para eso habría que cortarla en la fecha de pronóstico.

### 2.5 Concentración de eventos

En el maíz, las tres safras con más pérdidas concentran el 36 % de los casos. Eso no alcanza para explicar el resultado, pero indica que parte de la señal depende de pocos años.

---

## 3. Por qué el modelo no predice el evento

**3.1 La señal climática es débil frente a la variabilidad del rendimiento.** Las variables que tenemos (lluvia, días secos, temperatura, vapor de presión, NDVI, fPAR) explican una fracción pequeña de la variación de la anomalía. Por ejemplo, la correlación del NDVI con la anomalía es de 0,10 entre municipios y prácticamente cero dentro de ellos. Un evento raro, con tasa base de 5 % a 11 %, necesita una señal fuerte para separarlo, y no la tenemos.

**3.2 El objetivo mezcla sequía con otras causas.** Una caída de más de 20 % respecto de la tendencia puede deberse a sequía, pero también a heladas, granizo, plagas, enfermedades, errores de manejo, fallas en la cosecha o errores de registro en la estadística municipal. Las variables climáticas solo explican una parte de esas causas. Algunos casos extremos en los datos (por ejemplo, caídas de más de 50 % en municipios concretos) tienen causas que no están en el dataset.

**3.3 La vegetación no distingue sequía de otros factores.** El NDVI mide verdor, que baja por sequía, pero también por enfermedad, plaga, cosecha temprana o falta de siembra. En la prueba dentro de municipios, la señal desaparece, lo que indica que las diferencias de verdor entre años no reflejan en lo esencial la pérdida de rendimiento.

**3.4 Las fechas del cultivo son aproximadas.** El calendario de CY-Bench trae solo inicio y fin de temporada, una fecha por municipio. No tenemos fechas reales de siembra, floración ni llenado de grano. Las ventanas relativas a la siembra son una aproximación, y los resultados cambian con la elección de la ventana, como mostró la prueba de sensibilidad.

**3.5 El maíz de Brasil tiene dos safras.** El calendario no separa la safra de verano de la safrinha, así que parte de los años y municipios mezcla ciclos distintos con respuestas distintas a la sequía.

**3.6 La estadística municipal es un promedio.** El rendimiento por municipio mezcla lotes con manejos, suelos y tecnologías distintos. Una sequía que afecta una parte del municipio puede no verse en el promedio, y el clima de un punto puede no representar el municipio entero.

**3.7 La muestra de eventos es chica para la soja.** Con 42 eventos, cualquier AUC tiene un intervalo amplio. Un AUC de 0,71 puede ser en realidad 0,60 o 0,80.

**3.8 Las probabilidades no están calibradas.** La regresión logística balanceada da probabilidades infladas (Brier mayor al baseline). Hay que calibrarla antes de usarla como riesgo.

---

## 4. Notas sobre la calidad de los datos

- **Archivo procesado de soja (`df_procesado.xlsx`):** tenía valores corruptos por la exportación a Excel (punto decimal perdido en varias columnas). Los análisis finales de soja usaron el CSV generado por el pipeline (`final_df_with_soil_COMPLETE.csv`), que tiene valores en rangos físicos. Los resultados de la versión inicial, basados en el .xlsx, se descartaron.
- **Unidades de CY-Bench:** el rendimiento viene en t/ha; se convirtió a kg/ha. La radiación de AgERA5 está en J/m²/día. Los valores de VPD deben verificarse en su unidad (posible hPa).
- **Muestra:** en los análisis de vegetación se descartaron filas con NDVI o fPAR incompletos (71 en la comparación inicial, y 9.891 de 10.233 en la versión final).

---

## 5. Qué faltaría para tener un modelo exitoso

**Datos**
1. **Rendimiento a nivel de lote o productor**, no promedio municipal, con fecha de siembra y cosecha reales. Eso permitiría separar sequía de otras causas.
2. **Fechas fenológicas observadas** (emergencia, floración, llenado de grano) o al menos la fecha real de siembra por productor.
3. **Causas de pérdida registradas** (sequía, helada, granizo, plaga, enfermedad). Sin eso, el evento "pérdida" mezcla causas que el modelo no puede distinguir.
4. **Estado de riego** por lote, porque el maíz y la soja irrigados responden de forma distinta a la sequía.
5. **Humedad del suelo observada en el campo.** La humedad de GLDAS (CY-Bench) mostró la señal más consistente, pero es un producto de modelo. Una medición real a nivel de lote daría una referencia más directa del estrés hídrico.
6. **Historia más larga**: más de 20 años por municipio, para estimar tendencias y eventos con más precisión.
7. **Datos de cultivo y manejo**: cultivar, densidad de siembra, fertilización y fecha de siembra del segundo cultivo.

**Método**
1. **Cambiar el objetivo.** En lugar de predecir un evento binario, predecir la anomalía continua con un modelo que supere al baseline de mediana, o predecir la distribución de rendimientos con cuantiles. Hoy ningún modelo supera al baseline en magnitud.
2. **Separar los dos efectos:** diferencias entre lugares (que el modelo puede aprender con datos de estructura) y variaciones de cada año (que es la alerta que buscamos).
3. **Validación por año con ventana móvil**, como recomienda el paper de CY-Bench, para evitar optimismo cuando los años consecutivos están correlacionados.
4. **Comparar con el benchmark de CY-Bench** usando sus métricas (NRMSE, R²) y sus modelos de referencia, para saber si nuestros resultados están por debajo de lo que se logra con la misma información.
5. **Calibrar las probabilidades** antes de usarlas como riesgo.
6. **Usar NDVI y fPAR de forma más fina** (series completas por etapa, con anomalías respecto del promedio de cada lote), no solo promedios de ventana.

---

## 6. Conclusión

Con los datos disponibles (estadística municipal de rendimiento, clima diario, NDVI y fPAR satelitales y suelo), **no es posible predecir de forma confiable qué año tendrá una pérdida severa en un municipio dado**. Entre municipios hay una señal moderada (AUC de 0,62 a 0,75 según el cultivo y la variable), pero esa señal refleja diferencias estructurales de cada lugar y no la alerta temprana que buscamos. Dentro de cada municipio, casi todas las variables quedan en el azar. La excepción es la humedad del suelo de GLDAS, con un AUC de 0,55 y coeficiente negativo. A escala regional (Brasil Centro-Oeste y Argentina), los años con poca lluvia predicen mejor los años malos (AUC de 0,82), y la humedad del suelo no agrega un efecto propio. Existe, entonces, una alerta regional asociada al clima, pero no una alerta local confiable.

La causa principal no es el modelo, sino la información: el evento mezcla varias causas, el rendimiento es un promedio municipal, las fechas del cultivo son aproximadas y la muestra de eventos es chica. Un modelo útil de alerta temprana requiere datos a nivel de lote, fechas reales del cultivo, causas de pérdida registradas y, sobre todo, humedad del suelo observada. Mientras eso no esté disponible, el resultado honesto es una descripción de la relación entre clima, vegetación y rendimiento, no un pronóstico.

---

## Referencias

- Kallenberg, M., Paudel, D., et al. (2026). CY-Bench: a comprehensive benchmark dataset for sub-national crop yield forecasting. *Earth System Science Data*, 18, 3997–4018. https://doi.org/10.5194/essd-18-3997-2026
- Zenodo, CY-Bench versión 1.10. https://doi.org/10.5281/zenodo.17279151
- IBGE/SIDRA, tabla 5457 (soja) y tabla 1612 (maíz). https://sidra.ibge.gov.br
- INMET, BDMEP. https://bdmep.inmet.gov.br
- SoilGrids 2.0, ISRIC. https://rest.isric.org
