import pandas as pd
import numpy as np

print("Cargando datasets")

data_directory = "../data/"

df_2019 = pd.read_csv(data_directory + "hurto_agravado_arequipa_2019.csv")
df_2020 = pd.read_csv(data_directory + "hurto_agravado_arequipa_2020_adjusted.csv")
df_2021 = pd.read_csv(data_directory + "hurto_agravado_arequipa_2021.csv")
df_2022 = pd.read_csv(data_directory + "hurto_agravado_arequipa_2022.csv")
df_2023 = pd.read_csv(data_directory + "hurto_agravado_arequipa_2023.csv")
df_2024 = pd.read_csv(data_directory + "hurto_agravado_arequipa_2024.csv")

print(f"2019: {len(df_2019)} registros")
print(f"2020: {len(df_2020)} registros")
print(f"2021: {len(df_2021)} registros")
print(f"2022: {len(df_2022)} registros")
print(f"2023: {len(df_2023)} registros")
print(f"2024: {len(df_2024)} registros")

print("\nEstandarizando nombres de columnas")

df_2019.columns = df_2019.columns.str.upper()
df_2020.columns = df_2020.columns.str.upper()
df_2021.columns = df_2021.columns.str.upper()
df_2022.columns = df_2022.columns.str.upper()
df_2023.columns = df_2023.columns.str.upper()
df_2024.columns = df_2024.columns.str.upper()

print("Agregando columna ANIO")

if "ANIO" not in df_2019.columns:
    df_2019["ANIO"] = 2019
if "ANIO" not in df_2020.columns:
    df_2020["ANIO"] = 2020
if "ANIO" not in df_2021.columns:
    df_2021["ANIO"] = 2021
if "ANIO" not in df_2022.columns:
    df_2022["ANIO"] = 2022
df_2023["ANIO"] = 2023
if "ANIO" not in df_2024.columns:
    df_2024["ANIO"] = 2024

columnas_core = [
    "ANIO",
    "GENERICO",
    "ESPECIFICO",
    "MODALIDAD",
    "X",
    "Y",
    "LONGITUDE",
    "LATITUDE",
    "ID_DENUNCIA",
    "ID_MODALIDAD",
    "ID_GENERICO",
    "ID_ESPECIFICO",
    "UBIGEO_HECHO",
    "CUADRA",
    "CCDD",
    "CCPP",
    "CCDI",
    "NOMBDEP",
    "NOMBPROV",
    "NOMBDIST",
    "UBIGEO",
    "CAPITAL",
    "FUENTE"
]

def seleccionar_columnas_disponibles(df, columnas):
    df_resultado = pd.DataFrame()
    for col in columnas:
        if col in df.columns:
            df_resultado[col] = df[col]
        else:
            df_resultado[col] = np.nan
    return df_resultado

print("Unificando estructura de columnas")

df_2019_clean = seleccionar_columnas_disponibles(df_2019, columnas_core)
df_2020_clean = seleccionar_columnas_disponibles(df_2020, columnas_core)
df_2021_clean = seleccionar_columnas_disponibles(df_2021, columnas_core)
df_2022_clean = seleccionar_columnas_disponibles(df_2022, columnas_core)
df_2023_clean = seleccionar_columnas_disponibles(df_2023, columnas_core)
df_2024_clean = seleccionar_columnas_disponibles(df_2024, columnas_core)

print("Concatenando datasets")

df_completo = pd.concat(
    [
        df_2019_clean,
        df_2020_clean,
        df_2021_clean,
        df_2022_clean,
        df_2023_clean,
        df_2024_clean
    ],
    ignore_index=True
)

print(f"\nTotal de registros: {len(df_completo)}")
print(f"Total de columnas: {len(df_completo.columns)}")

print("\nAnalisis de valores nulos")

nulos = df_completo.isnull().sum()
porcentaje_nulos = (nulos / len(df_completo) * 100).round(2)

for col in nulos[nulos > 0].index:
    print(f"{col}: {nulos[col]} nulos ({porcentaje_nulos[col]}%)")

print("\nDistribucion por anio")
print(df_completo["ANIO"].value_counts().sort_index())

print("\nGuardando dataset unificado")
df_completo.to_csv(
    "hurto_agravado_arequipa_2019_2024_unificado.csv",
    index=False
)

print("\nPrimeros registros")
print(df_completo.head())

print("\nInformacion general del dataset")
print(df_completo.info())

print("\nEstadisticas descriptivas")
print(df_completo.describe())

print("\nProceso finalizado")
