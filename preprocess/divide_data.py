import pandas as pd
from sklearn.model_selection import train_test_split

# Ruta del archivo (ajusta según el dataset que quieras dividir)
# data_directory = "../data/"
file_name = "hurto_agravado_arequipa_2019_2024_unificado.csv"

# Leer el dataset
df = pd.read_csv(file_name)

# Mostrar tamaño original
print("Forma del dataset original:", df.shape)

# Dividir en 70% entrenamiento y 30% prueba
train_df, test_df = train_test_split(df, test_size=0.3, random_state=42)

# Mostrar tamaños resultantes
print("Conjunto de entrenamiento:", train_df.shape)
print("Conjunto de prueba:", test_df.shape)

# Guardar los resultados en la carpeta prep
output_dir = "prep/"
train_df.to_csv(output_dir + "train_data.csv", index=False)
test_df.to_csv(output_dir + "test_data.csv", index=False)

print("\n✅ División completada. Archivos guardados en '../prep/'")
