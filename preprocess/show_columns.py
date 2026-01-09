import pandas as pd
import os

def obtener_columnas_y_forma_archivos_csv():
    # Lista de archivos CSV a analizar
    nombres_archivos = [
        "hurto_agravado_arequipa_2019.csv",
        "hurto_agravado_arequipa_2020_filtrado.csv",
        "hurto_agravado_arequipa_2021.csv",
        "hurto_agravado_arequipa_2022.csv",
        "hurto_agravado_arequipa_2023.csv",
        "hurto_agravado_arequipa_2024.csv"
    ]

    # Directorio donde se encuentran los archivos
    directorio_data = "../data"

    print("Analisis de estructura de archivos CSV")
    print("=" * 60)

    for nombre in nombres_archivos:
        ruta_archivo = os.path.join(directorio_data, nombre)

        try:
            df = pd.read_csv(ruta_archivo)

            forma = df.shape
            columnas = df.columns.tolist()

            print(f"Archivo: {nombre}")
            print(f"Forma (filas, columnas): {forma}")
            print(f"Total de columnas: {forma[1]}")
            print("Nombres de las columnas:")

            for i, col in enumerate(columnas, 1):
                print(f"  {i}. {col}")

            print("-" * 60)

        except FileNotFoundError:
            print(f"Error: archivo no encontrado -> {ruta_archivo}")
            print("-" * 60)

        except Exception as e:
            print(f"Error al leer el archivo {nombre}: {e}")
            print("-" * 60)

if __name__ == "__main__":
    obtener_columnas_y_forma_archivos_csv()
