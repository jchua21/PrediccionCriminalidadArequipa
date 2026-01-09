import requests
import pandas as pd
import json
import time

# URL base del servicio
BASE_QUERY_URL = (
    "https://arcgis3.inei.gob.pe:6443/arcgis/rest/services/"
    "Datacrim/DATACRIM005_AGS_PUNTOSDELITOS_CIUDADANO/MapServer/79/query"
)

# Envelope que cubre todo Arequipa
AREQUIPA_ENVELOPE = {
    "xmin": -82,
    "ymin": -18.5,
    "xmax": -70,
    "ymax": -14,
    "spatialReference": {"wkid": 4326}
}

PAGE_SIZE = 300  # el servicio solo devuelve 300 por página
OUTPUT_CSV = "delitos_arequipa_completo.csv"

def fetch_all_features():
    all_features = []
    offset = 0
    page = 1
    session = requests.Session()

    while True:
        params = {
            "f": "json",
            "returnGeometry": "true",
            "outFields": "*",
            "geometry": json.dumps(AREQUIPA_ENVELOPE),
            "geometryType": "esriGeometryEnvelope",
            "inSR": 4326,
            "outSR": 4326,
            "spatialRel": "esriSpatialRelIntersects",
            "resultOffset": offset,
            "resultRecordCount": PAGE_SIZE,
            "orderByFields": "OBJECTID ASC"
        }

        print(f"📡 Consultando página {page} (offset={offset})...")
        resp = session.get(BASE_QUERY_URL, params=params, timeout=60)
        data = resp.json()

        features = data.get("features", [])
        count = len(features)
        if count == 0:
            print("✅ No se encontraron más resultados. Fin de la descarga.")
            break

        all_features.extend(features)
        print(f"📥 Página {page}: {count} registros (total: {len(all_features)})")

        # Si devuelve menos que PAGE_SIZE, es la última página
        if count < PAGE_SIZE:
            print("🔚 Última página detectada (menos de 300 registros).")
            break

        # Preparar siguiente iteración
        offset += PAGE_SIZE
        page += 1
        time.sleep(0.3)  # pausa leve para no saturar el servidor

    return all_features


def save_to_csv(features, filename):
    if not features:
        print("⚠️ No hay datos para guardar.")
        return

    records = []
    for f in features:
        attrs = f.get("attributes", {})
        geom = f.get("geometry", {})
        attrs["x_geom"] = geom.get("x")
        attrs["y_geom"] = geom.get("y")
        records.append(attrs)

    df = pd.DataFrame(records)
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    print(f"✅ Guardado en {filename} ({len(df)} registros).")


if __name__ == "__main__":
    print("Iniciando descarga completa de delitos en Arequipa...")
    features = fetch_all_features()
    save_to_csv(features, OUTPUT_CSV)
    print("🎉 Descarga finalizada correctamente.")
