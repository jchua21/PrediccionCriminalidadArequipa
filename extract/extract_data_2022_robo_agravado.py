import requests
import pandas as pd
import time
from datetime import datetime


def descargar_delitos_arequipa():
    """
    Descarga todos los delitos de Arequipa del servicio INEI
    y los guarda en un archivo CSV
    """

    # URL base del servicio
    base_url = "https://arcgis3.inei.gob.pe:6443/arcgis/rest/services/Datacrim/DATACRIM005_AGS_PUNTOSDELITOS_CIUDADANO/MapServer/107/query"

    # Parámetros de la consulta
    params = {
        'where': "NOMBDEP='AREQUIPA'",
        'outFields': '*',
        'returnGeometry': 'true',
        'f': 'json'
    }

    limit = 300  # Máximo de registros por petición
    offset = 0
    all_features = []

    print("🔍 Iniciando descarga de datos de delitos en Arequipa...")
    print("=" * 60)

    # Primero obtener el total de registros
    count_params = params.copy()
    count_params['returnCountOnly'] = 'true'

    try:
        response = requests.get(base_url, params=count_params, timeout=30)
        response.raise_for_status()
        total_count = response.json().get('count', 0)
        print(f"📊 Total de registros encontrados: {total_count}")
        print("=" * 60)
    except Exception as e:
        print(f"⚠️  No se pudo obtener el conteo total: {e}")
        total_count = None

    # Descargar datos en lotes
    batch_num = 1

    while True:
        print(f"\n📥 Descargando lote {batch_num} (offset: {offset})...")

        # Actualizar parámetros con offset y limit
        params['resultOffset'] = offset
        params['resultRecordCount'] = limit

        try:
            response = requests.get(base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Verificar si hay features
            features = data.get('features', [])

            if not features:
                print("✅ No hay más registros. Descarga completada.")
                break

            all_features.extend(features)
            print(f"   ✓ Descargados {len(features)} registros")
            print(f"   📊 Total acumulado: {len(all_features)} registros")

            # Verificar si se excedió el límite de transferencia
            exceeded = data.get('exceededTransferLimit', False)

            if not exceeded:
                print("✅ Última página alcanzada. Descarga completada.")
                break

            # Incrementar offset para la siguiente petición
            offset += limit
            batch_num += 1

            # Pequeña pausa para no saturar el servidor
            time.sleep(0.5)

        except requests.exceptions.RequestException as e:
            print(f"❌ Error en la petición: {e}")
            print(f"   Reintentando en 5 segundos...")
            time.sleep(5)
            continue
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            break

    # Convertir a DataFrame
    if not all_features:
        print("\n⚠️  No se encontraron datos para procesar.")
        return

    print("\n" + "=" * 60)
    print("🔄 Procesando datos...")

    # Extraer atributos y geometría
    records = []
    for feature in all_features:
        record = feature['attributes'].copy()
        geometry = feature.get('geometry', {})
        record['LONGITUDE'] = geometry.get('x')
        record['LATITUDE'] = geometry.get('y')
        records.append(record)

    df = pd.DataFrame(records)

    # Generar nombre de archivo con timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"../delitos_arequipa_2022_robo_agravado.csv"

    # Guardar a CSV
    df.to_csv(filename, index=False, encoding='utf-8-sig')

    print("=" * 60)
    print(f"✅ Datos guardados exitosamente en: {filename}")
    print(f"📊 Total de registros: {len(df)}")
    print(f"📋 Columnas disponibles: {len(df.columns)}")
    print("\n📈 Resumen de datos:")
    print(f"   - Modalidades únicas: {df['MODALIDAD'].nunique()}")
    print(f"   - Distritos únicos: {df['NOMBDIST'].nunique()}")
    print(f"   - Provincias únicas: {df['NOMBPROV'].nunique()}")

    # Mostrar primeros registros
    print("\n📄 Primeras 5 filas:")
    print(df[['GENERICO', 'ESPECIFICO', 'MODALIDAD', 'NOMBDIST', 'LATITUDE', 'LONGITUDE']].head())

    return df


if __name__ == "__main__":
    df = descargar_delitos_arequipa()
    print("\n✨ Proceso completado exitosamente!")