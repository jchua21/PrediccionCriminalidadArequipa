import requests
import pandas as pd
import time
from datetime import datetime


def descargar_delitos_por_year(year, id_modalidad):
    """
    Descarga todos los delitos de Arequipa para un year y modalidad específica
    """
    base_url = "https://arcgis3.inei.gob.pe:6443/arcgis/rest/services/Datacrim/DATACRIM005_AGS_PUNTOSDELITOS_CIUDADANO/MapServer/{}/query".format(id_modalidad)

    params = {
        'where': "NOMBDEP='AREQUIPA'",
        'outFields': '*',
        'returnGeometry': 'true',
        'f': 'json'
    }

    limit = 300
    offset = 0
    all_features = []

    print(f"\n🔍 Descargando Hurto Agravado - Year {year} (ID: {id_modalidad})...")
    print("=" * 60)

    # Obtener conteo total
    count_params = params.copy()
    count_params['returnCountOnly'] = 'true'

    try:
        response = requests.get(base_url, params=count_params, timeout=30)
        response.raise_for_status()
        total_count = response.json().get('count', 0)
        print(f"📊 Total de registros encontrados: {total_count}")
    except Exception as e:
        print(f"⚠️  No se pudo obtener el conteo total: {e}")
        total_count = None

    # Descargar datos en lotes
    batch_num = 1

    while True:
        print(f"📥 Lote {batch_num} (offset: {offset})...", end=' ')

        params['resultOffset'] = offset
        params['resultRecordCount'] = limit

        try:
            response = requests.get(base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            features = data.get('features', [])

            if not features:
                print("✅ Completado")
                break

            all_features.extend(features)
            print(f"✓ {len(features)} registros ({len(all_features)} total)")

            exceeded = data.get('exceededTransferLimit', False)

            if not exceeded:
                print("✅ Última página alcanzada")
                break

            offset += limit
            batch_num += 1
            time.sleep(0.5)

        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            print(f"   Reintentando en 5 segundos...")
            time.sleep(5)
            continue
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            break

    return all_features


def procesar_y_guardar(features, year):
    """
    Procesa las features y guarda el CSV
    """
    if not features:
        print(f"⚠️  No hay datos para el year {year}")
        return None

    print(f"\n🔄 Procesando datos de {year}...")

    records = []
    for feature in features:
        record = feature['attributes'].copy()
        geometry = feature.get('geometry', {})
        record['LONGITUDE'] = geometry.get('x')
        record['LATITUDE'] = geometry.get('y')
        records.append(record)

    df = pd.DataFrame(records)

    filename = f"hurto_agravado_arequipa_{year}.csv"
    df.to_csv(filename, index=False, encoding='utf-8-sig')

    print(f"✅ Guardado: {filename}")
    print(f"   📊 Registros: {len(df)}")
    if 'NOMBDIST' in df.columns:
        print(f"   📍 Distritos: {df['NOMBDIST'].nunique()}")

    return df


def main():
    """
    Descarga Hurto Agravado para todos los years (2016-2024)
    """
    # Mapeo de years a IDs de modalidad (según tu documento)
    years_modalidades = {
        2016: 14,   # Hurto agravado 2016
        2017: 31,   # Hurto agravado 2017
        2018: 47,   # Hurto agravado 2018
        2019: 63,   # Hurto agravado 2019
        2020: 79,   # Hurto agravado 2020
        2021: 95,   # Hurto agravado 2021
        2022: 111,  # Hurto agravado 2022
        2023: 127,  # Hurto agravado 2023
        2024: 143   # Hurto agravado 2024
    }

    print("=" * 60)
    print("🚀 DESCARGA DE HURTO AGRAVADO - AREQUIPA")
    print("   Years: 2016-2024")
    print("=" * 60)

    resultados = {}

    for year, id_modalidad in sorted(years_modalidades.items()):
        features = descargar_delitos_por_year(year, id_modalidad)
        df = procesar_y_guardar(features, year)
        resultados[year] = len(df) if df is not None else 0
        time.sleep(1)  # Pausa entre years

    # Resumen final
    print("\n" + "=" * 60)
    print("📊 RESUMEN FINAL")
    print("=" * 60)
    total = 0
    for year, count in sorted(resultados.items()):
        print(f"   {year}: {count:,} registros")
        total += count
    print("=" * 60)
    print(f"   TOTAL: {total:,} registros")
    print("\n✨ ¡Proceso completado exitosamente!")


if __name__ == "__main__":
    main()
