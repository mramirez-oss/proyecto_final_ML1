# Datos utilizados

## 1. Fuente y tamaño del dataset

**Fuente:** CY-Bench v1.10 (Kallenberg et al., 2026; Zenodo 17279151), benchmark de rendimiento subnacional de maíz. Los datos de rendimiento son estadísticas oficiales de cada país. Clima de AgERA5, humedad del suelo de GLDAS y suelo de WISE.

**Periodo:** rendimiento desde 1990 en EE. UU. y desde 1970 en Argentina; clima desde 2001 y humedad del suelo desde 2003. Los modelos usan años de cosecha 2004–2023, porque la humedad del suelo es el primer predictor que exige ese inicio.

**Tamaño por modelo de condados (una fila por unidad y año):**

| País | Unidades | Filas | Train (≤2014) | Validación (2015–2018) | Test (2019–2023) |
|---|---|---|---|---|---|
| Brasil (Centro-Oeste) | 466 | 8.881 | 4.956 | 1.773 | 2.152 |
| Argentina | 315 | 5.283 | 2.761 | 1.075 | 1.447 |
| Estados Unidos | 2.125 | 31.661 | 18.633 | 5.738 | 7.290 |

Los datos de Brasil incluyen solo los estados de MS, MT, GO y DF. Argentina no tiene código de provincia en el identificador, así que es un solo grupo.

**Columnas en bruto utilizadas:**
- Rendimiento: `adm_id`, `harvest_year`, `yield` (t/ha), `harvest_area`.
- Calendario: `adm_id`, `sos`, `eos` (día del año).
- Humedad: `adm_id`, `date`, `ssm`, `rsm`.
- Clima: `adm_id`, `date`, `prec`.
- Suelo: `adm_id`, `awc`, `bulk_density`, `drainage_class`.

Los demás campos (producción, tmin, tmax, vpd, et0, cwb, rad) están en los archivos pero no entran en el modelo final.

## 2. Tipos de variables

**Predictores en el modelo de rendimiento:**
- **Numéricas: 6** en el modelo base con clima (`prec_c90`, `dry_c90`, `rsm_w`, `rsm_full`, `ssm_w`, `anomalia_lag1`).
- **Numéricas adicionales con suelo: 4** (`awc`, `bulk_density`, `drainage_class`, `dry_x_awc`). El suelo no mejoró el modelo.
- **Categórica: 1** (`estado`, codificada con one-hot).

**Variable objetivo:** `yield_kg` (rendimiento en kg/ha), reconstruido como tendencia + anomalía predicha.

**Variables de los modelos de categorías:** `cat`, categórica ordenada de 5 niveles (severa, baja, normal, positiva, buena).

## 3. Balanceo de clases

No se aplicó SMOTE ni undersampling. Las clases se balancearon con `class_weight="balanced"` en la regresión logística.

**Proporción de pérdidas severas por partición (anomalía menor a −20 %):**

| País | Train | Validación | Test |
|---|---|---|---|
| Brasil | 8,3 % | 15,1 % | 14,8 % |
| Argentina | 26,5 % | 9,3 % | 22,3 % |
| Estados Unidos | 14,1 % | 5,4 % | 8,2 % |

La tasa cambia mucho entre particiones, sobre todo en Argentina. Eso afecta la lectura de las métricas de alerta. Por eso se reporta con esa advertencia y no se corrigió artificialmente.

## 4. Feature engineering

**Derivadas del rendimiento:**
- `tendencia`: recta de años previos del condado, ajustada solo con esos años (mínimo 3). Es la base del modelo.
- `anomalia` = rendimiento − tendencia. `anom_pct` = anomalía / tendencia × 100.
- `anomalia_lag1`: anomalía del año anterior del mismo condado.
- `tend10`: tendencia de los últimos 10 años previos. Se evaluó y se descartó.

**Derivadas del calendario:**
- `sos` y `eos` redondeados a días enteros.
- `cruza` (la temporada cruza el año) y `largo` (duración en días).

**Ventanas climáticas (desde la siembra, `ds` = días desde `sos`):**
- `prec_c90`: lluvia acumulada hasta el día 90.
- `dry_c90`: días con lluvia menor a 1 mm hasta el día 90.
- `rsm_w` y `ssm_w`: promedio diario de humedad en la ventana de días 40 a 90.
- `rsm_full`: promedio de humedad rsm en toda la temporada.
- Filtro de cobertura: solo se usan temporadas con al menos 80 % de días válidos.

**Interacciones:** `dry_x_awc` = días secos × capacidad de agua del suelo.

**Variables regionales (modelo de alerta):** promedios por país y año, centrados por país y estandarizados dentro del país, para que un país con más lluvia en general no se confunda con un año húmedo. Un año es malo si al menos el 20 % de sus municipios tienen pérdida severa.

**Selección de features:**
- En el modelo regional se seleccionaron las variables de clima con |r| ≥ 0,2 contra la anomalía, calculado solo en train.
- En el modelo de condados se usó una lista fija de variables de clima, y el suelo se evaluó después como prueba. No mejoró el modelo y se descartó.
- La lluvia y los días secos están muy correlacionados (r ≈ −0,63), así que el modelo final no combina días secos con lluvia.

## 5. Preprocesamiento

- **Nulos:** las filas sin humedad del suelo o sin clima suficiente se descartan por temporada, no se imputan. Después del merge con suelo no quedó ninguna fila sin datos en EE. UU. Después del cálculo de la tendencia y de la anomalía del año anterior se descartan los primeros años de cada condado, porque no tienen historia suficiente.
- **Duplicados:** un registro por unidad y año. Si hay más de uno, se conserva el de mayor área cosechada.
- **Unidades:** rendimiento de t/ha a kg/ha (× 1.000). Humedad en kg/m². Precipitación en mm por día.
- **Outliers:** no se eliminaron. Las pérdidas fuertes son justamente lo que se quiere predecir. Se revisaron valores extremos de suelo (capacidad de agua de hasta 37,6 cm/m en suelos de drenaje clase 1, arenosos u orgánicos) y se mantuvieron por ser coherentes.
- **Escalado:** `StandardScaler` dentro de cada pipeline, ajustado solo con train.
- **Codificación:** `OneHotEncoder` para `estado`, con `handle_unknown="ignore"` para no fallar con estados nuevos en test.
- **Partición:** temporal, sin mezclar años entre particiones. La validación agrupada por condado se usó como prueba adicional.


