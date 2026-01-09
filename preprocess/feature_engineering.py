import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from math import radians, sin, cos, sqrt, atan2

# Cargar datos
df = pd.read_csv('hurto_agravado_arequipa_2019_2024_unificado.csv')

# 1. Limpieza inicial
df = df.drop(columns=['X', 'Y'])
print("Valores nulos por columna:")
print(df.isnull().sum())

# 2. Features geográficas
def calcular_distancia_haversine(lat1, lon1, lat2, lon2):
    R = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c

CENTRO_LAT = -16.3988
CENTRO_LON = -71.5350

df['DISTANCIA_CENTRO_KM'] = df.apply(
    lambda row: calcular_distancia_haversine(
        row['LATITUDE'], row['LONGITUDE'],
        CENTRO_LAT, CENTRO_LON
    ), axis=1
)

df['ZONA_NORTE'] = (df['LATITUDE'] > CENTRO_LAT).astype(int)
df['ZONA_ESTE'] = (df['LONGITUDE'] > CENTRO_LON).astype(int)
df['CUADRANTE'] = df['ZONA_NORTE'].astype(str) + df['ZONA_ESTE'].astype(str)

df['DELITOS_POR_CUADRA'] = df.groupby('CUADRA')['ID_DENUNCIA'].transform('count')
df['DELITOS_POR_DISTRITO'] = df.groupby('NOMBDIST')['ID_DENUNCIA'].transform('count')
df['DELITOS_POR_PROVINCIA'] = df.groupby('NOMBPROV')['ID_DENUNCIA'].transform('count')

# 3. Features de criminalidad
df['FREQ_GENERICO'] = df.groupby('GENERICO')['ID_DENUNCIA'].transform('count')
df['FREQ_ESPECIFICO'] = df.groupby('ESPECIFICO')['ID_DENUNCIA'].transform('count')
df['FREQ_MODALIDAD'] = df.groupby('MODALIDAD')['ID_DENUNCIA'].transform('count')

df['RATIO_MODALIDAD_DISTRITO'] = (
    df.groupby(['NOMBDIST', 'MODALIDAD'])['ID_DENUNCIA'].transform('count') /
    df['DELITOS_POR_DISTRITO']
)

df['DELITOS_ANIO_DISTRITO'] = df.groupby(
    ['ANIO', 'NOMBDIST']
)['ID_DENUNCIA'].transform('count')

umbral_zona_caliente = df['DELITOS_POR_DISTRITO'].quantile(0.80)
df['ES_ZONA_CALIENTE'] = (df['DELITOS_POR_DISTRITO'] > umbral_zona_caliente).astype(int)

# 4. Features temporales
delitos_por_anio = df.groupby('ANIO')['ID_DENUNCIA'].count().to_dict()
df['TOTAL_DELITOS_ANIO'] = df['ANIO'].map(delitos_por_anio)
df['CRECIMIENTO_ANIO'] = df.groupby('NOMBDIST')['TOTAL_DELITOS_ANIO'].diff()

# 5. Features de interacción
df['DISTRITO_MODALIDAD'] = df['NOMBDIST'] + '_' + df['MODALIDAD']
df['ANIO_DISTRITO'] = df['ANIO'].astype(str) + '_' + df['NOMBDIST']

le_combo = LabelEncoder()
df['DISTRITO_MODALIDAD_ENC'] = le_combo.fit_transform(df['DISTRITO_MODALIDAD'])

# 6. Encoding de variables categóricas
le_distrito = LabelEncoder()
le_modalidad = LabelEncoder()
le_generico = LabelEncoder()
le_especifico = LabelEncoder()

df['DISTRITO_ENC'] = le_distrito.fit_transform(df['NOMBDIST'])
df['MODALIDAD_ENC'] = le_modalidad.fit_transform(df['MODALIDAD'])
df['GENERICO_ENC'] = le_generico.fit_transform(df['GENERICO'])
df['ESPECIFICO_ENC'] = le_especifico.fit_transform(df['ESPECIFICO'])

# 7. Estadísticas por zona
df['LAT_MEDIA_DISTRITO'] = df.groupby('NOMBDIST')['LATITUDE'].transform('mean')
df['LON_MEDIA_DISTRITO'] = df.groupby('NOMBDIST')['LONGITUDE'].transform('mean')
df['LAT_STD_DISTRITO'] = df.groupby('NOMBDIST')['LATITUDE'].transform('std')
df['LON_STD_DISTRITO'] = df.groupby('NOMBDIST')['LONGITUDE'].transform('std')

df['DISPERSION_GEOGRAFICA'] = np.sqrt(
    df['LAT_STD_DISTRITO'] ** 2 + df['LON_STD_DISTRITO'] ** 2
)

# 8. Capitalidad
df['ES_CAPITAL'] = (df['NOMBDIST'] == df['CAPITAL']).astype(int)

# 9. Limpieza final
columnas_eliminar = [
    'ID_DENUNCIA',
    'ID_MODALIDAD', 'ID_GENERICO', 'ID_ESPECIFICO',
    'UBIGEO_HECHO', 'UBIGEO',
    'CCDD', 'CCPP', 'CCDI',
    'DISTRITO_MODALIDAD', 'ANIO_DISTRITO',
    'ZONA_NORTE', 'ZONA_ESTE'
]

df_model = df.drop(columns=columnas_eliminar, errors='ignore')
df_model = df_model.fillna(0)

# 10. Resumen
print("Feature engineering completado")
print("Dimensiones finales:", df_model.shape)
print("Total de features:", len(df_model.columns))
print(df_model.head())
