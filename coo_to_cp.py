import os
import time
import json
import requests
import pandas as pd

# ========== CONFIGURACIÓN ==========
API_KEY = "AIzaSyDn1WqH6_Ry1zSf50OXrB9r5A8voS9_hU4"               # <-- Pega aquí tu API Key de Google
INPUT_FILE = "coordenadas.xlsx"           # Archivo de entrada
INPUT_SHEET = 0                           # Hoja de Excel (índice o nombre)
LAT_COL = "Latitud"                       # Columna con latitud
LON_COL = "Longitud"                      # Columna con longitud

OUTPUT_FILE = "coordenadas_cp_municipio_colonia.xlsx"
CHECKPOINT_FILE = "coordenadas_checkpoint.xlsx"
CACHE_FILE = "geo_cache.json"

CHECKPOINT_EVERY = 50                     # Guardar cada N filas
REQUEST_SLEEP = 0.25                      # Pausa entre peticiones
MAX_RETRIES = 5                           # Reintentos máximos
BACKOFF_BASE = 1.5                        # Multiplicador entre reintentos
# ====================================

GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"


def coord_key(lat, lon, ndigits=6):
    """Clave redondeada para la caché."""
    try:
        return f"{round(float(lat), ndigits)},{round(float(lon), ndigits)}"
    except Exception:
        return f"{lat},{lon}"


def load_cache(path):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_cache(cache, path):
    tmp = path + ".tmp.json"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False)
    os.replace(tmp, path)


def extract_fields(geo_data):
    """Extrae código postal, municipio y colonia del JSON de Google."""
    codigo_postal = municipio = colonia = ""
    for comp in geo_data.get("address_components", []):
        tipos = comp.get("types", [])
        if "postal_code" in tipos:
            codigo_postal = comp.get("long_name", "")
        elif "sublocality" in tipos or "neighborhood" in tipos:
            colonia = comp.get("long_name", "")
        elif "locality" in tipos or "administrative_area_level_2" in tipos:
            municipio = comp.get("long_name", "")
    return codigo_postal, municipio, colonia


def get_location_data(lat, lon, session):
    """Consulta la API y devuelve (CP, Municipio, Colonia)."""
    params = {
        "latlng": f"{lat},{lon}",
        "key": API_KEY,
        "language": "es"
    }
    r = session.get(GEOCODE_URL, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()

    status = data.get("status", "")
    if status == "OK" and data.get("results"):
        # usamos el primer resultado
        cp, mun, col = extract_fields(data["results"][0])
        # si faltan campos, intentamos con los demás resultados
        if not cp or not mun or not col:
            for res in data["results"][1:]:
                cp2, mun2, col2 = extract_fields(res)
                cp = cp or cp2
                mun = mun or mun2
                col = col or col2
        return {"Codigo_Postal": cp, "Municipio": mun, "Colonia": col}
    elif status in {"OVER_QUERY_LIMIT", "RESOURCE_EXHAUSTED"}:
        raise RuntimeError("RATE_LIMIT")
    elif status == "UNKNOWN_ERROR":
        raise RuntimeError("TEMP_ERROR")
    else:
        return {"Codigo_Postal": "", "Municipio": "", "Colonia": ""}


def save_excel_atomic(df, path):
    """Guarda Excel de forma segura (evita corrupción)."""
    base, ext = os.path.splitext(path)
    if ext.lower() not in (".xlsx", ".xlsm", ".xltx", ".xltm"):
        ext = ".xlsx"
    tmp = f"{base}.tmp{ext}"
    df.to_excel(tmp, index=False)
    os.replace(tmp, path)


def main():
    if API_KEY.startswith("TU_API_KEY"):
        raise RuntimeError("⚠️ Configura tu API_KEY antes de ejecutar el script.")

    df = pd.read_excel(INPUT_FILE, sheet_name=INPUT_SHEET)
    if "Codigo_Postal" not in df.columns:
        df["Codigo_Postal"] = ""
    if "Municipio" not in df.columns:
        df["Municipio"] = ""
    if "Colonia" not in df.columns:
        df["Colonia"] = ""

    cache = load_cache(CACHE_FILE)
    session = requests.Session()

    total = len(df)
    processed_since_ckpt = 0
    print(f"Total de filas: {total}")

    for i, row in df.iterrows():
        lat, lon = row[LAT_COL], row[LON_COL]

        if pd.isna(lat) or pd.isna(lon) or (lat == "" or lon == ""):
            continue

        key = coord_key(lat, lon)
        if key in cache:
            info = cache[key]
        else:
            retries = 0
            while True:
                try:
                    info = get_location_data(lat, lon, session)
                    cache[key] = info
                    break
                except RuntimeError as e:
                    if str(e) in {"RATE_LIMIT", "TEMP_ERROR"} and retries < MAX_RETRIES:
                        wait = min(30, (BACKOFF_BASE ** retries))
                        print(f"⏳ Esperando {wait:.1f}s (fila {i+1})…")
                        time.sleep(wait)
                        retries += 1
                        continue
                    else:
                        info = {"Codigo_Postal": "", "Municipio": "", "Colonia": ""}
                        break
                except Exception as e:
                    print(f"⚠️ Error en fila {i+1}: {e}")
                    info = {"Codigo_Postal": "", "Municipio": "", "Colonia": ""}
                    break

            time.sleep(REQUEST_SLEEP)

        df.at[i, "Codigo_Postal"] = info.get("Codigo_Postal", "")
        df.at[i, "Municipio"] = info.get("Municipio", "")
        df.at[i, "Colonia"] = info.get("Colonia", "")

        processed_since_ckpt += 1
        if processed_since_ckpt >= CHECKPOINT_EVERY:
            print(f"💾 Guardando checkpoint (fila {i+1}/{total})…")
            # save_excel_atomic(df, CHECKPOINT_FILE)
            # save_cache(cache, CACHE_FILE)
            processed_since_ckpt = 0

    print("✅ Proceso terminado. Guardando resultados finales…")
    save_excel_atomic(df, OUTPUT_FILE)
    # save_cache(cache, CACHE_FILE)
    print(f"📦 Archivo final: {OUTPUT_FILE}")
    # print(f"🗂️  Caché: {CACHE_FILE}")


if __name__ == "__main__":
    main()
