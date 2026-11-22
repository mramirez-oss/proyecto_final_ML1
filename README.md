# Alerta anticipada de años malos de maíz (Argentina, Brasil y Estados Unidos)

Modelo regional que estima la probabilidad de un año malo de pérdidas de rendimiento de maíz, usando solo información disponible hasta el día 90 después de la siembra. Usa humedad superficial del suelo (GLDAS) y se valida dejando afuera un año completo por vez.

**Resultado principal:** AUC calibrado de 0,76 (IC 95 % entre 0,62 y 0,89). Ver `informe/informe_modelo_final.md`.

**Portal TP4:** https://mramirez-oss.github.io/proyecto_final_ML1/

## Estructura del repositorio

```
.
├── README.md
├── .gitignore
├── cuadernos/
│   ├── 01_alerta_anticipada.ipynb
│   ├── 02_modelo_final_alerta.ipynb
│   ├── 03_maiz_regional_anomalia.ipynb
│   └── 04_maiz_tres_paises.ipynb
├── scripts/
│   └── filtrar_meteo_us.py
├── informe/
│   ├── informe_modelo_final.md
│   └── informe_prediccion_perdida_severa.md
└── exploracion/            (opcional: pasos intermedios)
    └── *.ipynb
```

## Datos (no incluidos en el repositorio)

Los datos no se redistribuyen. Hay que descargarlos desde la fuente original.

**CY-Bench (rendimiento, calendario, humedad del suelo, clima)**
- Zenodo: https://doi.org/10.5281/zenodo.11502142 (versión 1.10: https://zenodo.org/records/17279151)
- Licencia: European Union Public License 1.2
- Archivo: `cybench-data.zip` (6,2 GB)

**Extraer solo lo necesario** (en Git Bash o WSL, desde la carpeta donde está el zip):

```bash
unzip cybench-data.zip "*maize/BR/*" "*maize/AR/*" "*maize/US/*" -d cybench
```

Después, copiar los archivos a la carpeta `datos/` según el cuadro de abajo.

### Archivos necesarios

```
datos/
├── BR/
│   ├── crop_calendar_maize_BR.csv
│   ├── yield_maize_BR.csv
│   ├── soil_moisture_maize_BR.csv
│   └── meteo_co_completo.csv.gz      (generado por el cuaderno 01 o a partir de meteo_maize_BR.csv)
├── AR/
│   ├── crop_calendar_maize_AR.csv
│   ├── yield_maize_AR.csv
│   ├── soil_moisture_maize_AR.csv
│   └── meteo_maize_AR.csv
└── US/
    ├── crop_calendar_maize_US.csv
    ├── yield_maize_US.csv
    ├── soil_moisture_maize_US.csv
    └── meteo_maize_US_filtrado.csv.gz  (generado con scripts/filtrar_meteo_us.py)
```

Los cuadernos leen estas rutas relativas. Hay que ejecutarlos desde la carpeta que contiene `datos/`.

## Cuadernos

| Cuaderno | Qué hace | Datos que necesita | Orden |
|---|---|---|---|
| `01_alerta_anticipada.ipynb` | Arma la tabla regional por país y año con clima hasta el día de corte. Compara modelos, matrices de confusión, curvas, sensibilidad al corte y exporta `tabla_regional_corte90.csv`. | Los tres países completos | 1 |
| `02_modelo_final_alerta.ipynb` | Modelo final: calibración sin fuga, bootstrap por año, tabla de umbrales y predicciones. | `tabla_regional_corte90.csv` (generado por el 01) | 2 |
| `03_maiz_regional_anomalia.ipynb` | Modelo regional de rendimiento por estado y safra, con anomalía como objetivo. | Brasil y Argentina | Independiente |
| `04_maiz_tres_paises.ipynb` | Señal local y regional con los tres países. | Los tres países | Independiente |

El cuaderno 01 necesita `meteo_co_completo.csv.gz` en la carpeta de Brasil, y el de Estados Unidos necesita el archivo filtrado. Si falta alguno, el cuaderno lo avisa y omite ese país.

## Scripts

- `scripts/filtrar_meteo_us.py`: filtra el clima diario de Estados Unidos a los condados `US-` y a los años 2003–2023. Lee por bloques, así que no necesita mucha memoria. Entrada: `US/meteo_maize_US.csv`. Salida: `US/meteo_maize_US_filtrado.csv.gz`.

## Requisitos

Python 3.10 o superior.

```bash
pip install pandas numpy scikit-learn matplotlib openpyxl
```

## Notas

- La lectura de Estados Unidos es pesada (unos 23 millones de filas de clima). Se procesa por bloques y puede tardar varios minutos.
- Los resultados corresponden a la versión 1.10 de CY-Bench. Versiones posteriores pueden cambiar las cifras.
- Los cuadernos de `exploracion/` son pasos intermedios del análisis. No hacen falta para reproducir el modelo final.
