import pandas as pd

# Cargar el archivo
df = pd.read_csv('../data/hurto_agravado_arequipa_2020.csv')

# Filtrar solo Arequipa (UBIGEO que empieza con "4")
df_arequipa = df[df['UBIGEO_HECHO'].astype(str).str.startswith('4')].copy()

# Asegurarnos que UBIGEO_HECHO sea string y tenga 6 dígitos
df_arequipa['UBIGEO_HECHO'] = df_arequipa['UBIGEO_HECHO'].astype(str).str.zfill(6)

# Extraer los componentes del UBIGEO
df_arequipa['CCDD'] = df_arequipa['UBIGEO_HECHO'].str[0:2]  # Departamento
df_arequipa['CCPP'] = df_arequipa['UBIGEO_HECHO'].str[2:4]  # Provincia
df_arequipa['CCDI'] = df_arequipa['UBIGEO_HECHO'].str[4:6]  # Distrito

# Mapear a nombres (para Arequipa)
# Departamento
df_arequipa['NOMBDEP'] = 'AREQUIPA'

# Mapeo de provincias de Arequipa
provincia_map = {
    '01': 'AREQUIPA',
    '02': 'CAMANA',
    '03': 'CARAVELI',
    '04': 'CASTILLA',
    '05': 'CAYLLOMA',
    '06': 'CONDESUYOS',
    '07': 'ISLAY',
    '08': 'LA UNION'
}

df_arequipa['NOMBPROV'] = df_arequipa['CCPP'].map(provincia_map)

# Mapeo de distritos (aquí necesitarías un mapeo completo)
# Por ahora dejaré un ejemplo básico, puedes expandirlo
distrito_map = {
    # Arequipa provincia
    '0101': 'AREQUIPA',
    '0102': 'ALTO SELVA ALEGRE',
    '0103': 'CAYMA',
    '0104': 'CERRO COLORADO',
    '0105': 'CHARACATO',
    '0106': 'CHIGUATA',
    '0107': 'JACOBO HUNTER',
    '0108': 'JOSE LUIS BUSTAMANTE Y RIVERO',
    '0109': 'LA JOYA',
    '0110': 'MARIANO MELGAR',
    '0111': 'MIRAFLORES',
    '0112': 'MOLLEBAYA',
    '0113': 'PAUCARPATA',
    '0114': 'POCSI',
    '0115': 'POLOBAYA',
    '0116': 'QUEQUEÑA',
    '0117': 'SABANDIA',
    '0118': 'SACHACA',
    '0119': 'SAN JUAN DE SIGUAS',
    '0120': 'SAN JUAN DE TARUCANI',
    '0121': 'SANTA ISABEL DE SIGUAS',
    '0122': 'SANTA RITA DE SIGUAS',
    '0123': 'SOCABAYA',
    '0124': 'TIABAYA',
    '0125': 'UCHUMAYO',
    '0126': 'VITOR',
    '0127': 'YANAHUARA',
    '0128': 'YARABAMBA',
    '0129': 'YURA',
    # Agregar más distritos según necesites...
}

# Crear clave para mapear distrito (CCPP + CCDI)
df_arequipa['COD_DIST'] = df_arequipa['CCPP'] + df_arequipa['CCDI']
df_arequipa['NOMBDIST'] = df_arequipa['COD_DIST'].map(distrito_map)

# Si quieres, puedes eliminar la columna temporal COD_DIST
df_arequipa = df_arequipa.drop('COD_DIST', axis=1)

# Verificar resultados
print(f"Registros de Arequipa: {len(df_arequipa)}")
print("\nDistribución por provincia:")
print(df_arequipa['NOMBPROV'].value_counts())

print("\nPrimeras filas con las nuevas columnas:")
print(df_arequipa[['UBIGEO_HECHO', 'CCDD', 'CCPP', 'CCDI', 'NOMBDEP', 'NOMBPROV', 'NOMBDIST']].head(10))

# Guardar el resultado
df_arequipa.to_csv('hurto_agravado_arequipa_completo.csv', index=False)