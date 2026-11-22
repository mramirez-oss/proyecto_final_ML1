import os
import pandas as pd

ENTRADA = "US/meteo_maize_US.csv"          # ajustá la ruta si el archivo tiene otro nombre
SALIDA = "US/meteo_maize_US_filtrado.csv.gz"
ID_RE = r"^US-"
YEAR_MIN, YEAR_MAX = 2003, 2023
COLS = ["adm_id", "date", "prec"]

if os.path.exists(SALIDA):
    print("Ya existe:", SALIDA)
else:
    partes = []
    total = 0
    for chunk in pd.read_csv(ENTRADA, chunksize=500_000, low_memory=False, usecols=COLS):
        total += len(chunk)
        chunk = chunk[chunk["adm_id"].astype(str).str.match(ID_RE)]
        yr = chunk["date"].astype(str).str[:4].astype(int)
        partes.append(chunk[yr.between(YEAR_MIN, YEAR_MAX)])
    out = pd.concat(partes, ignore_index=True)
    out.to_csv(SALIDA, index=False, compression="gzip")
    print(f"Filas leídas: {total:,} | filas guardadas: {len(out):,}")
    print("Condados:", out["adm_id"].nunique())
    print("Columnas:", out.columns.tolist())