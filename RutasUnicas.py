import pandas as pd

# ========== CONFIGURACIÓN ==========
INPUT_FILE = "export_Reporte_MAE__.xlsx"     # Archivo de entrada
OUTPUT_FILE = "RutasUnicas.xlsx"      # Archivo de salida
SHEET_NAME = 0                        # Hoja de Excel (0 = primera)
COLUMN_NAME = "Desc Ruta"             # Nombre exacto de la columna
# ===================================

# Carga el archivo
df = pd.read_excel(INPUT_FILE, sheet_name=SHEET_NAME)

# Normaliza el texto para evitar errores por mayúsculas/minúsculas
df[COLUMN_NAME] = df[COLUMN_NAME].astype(str)

# Palabras o patrones que deben eliminarse
palabras_excluir = ["Dominical", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10"]

# 1️⃣ Creamos una máscara de exclusión
mask_excluir = df[COLUMN_NAME].str.contains("|".join(palabras_excluir), case=False, na=False)

# 2️⃣ Creamos una máscara para "T1"
mask_t1 = df[COLUMN_NAME].str.contains("T1", case=False, na=False)

# 3️⃣ Combinamos reglas:
# Nos quedamos con todo lo que:
#   - Contiene "T1"
#   - O NO contiene ninguno de los términos prohibidos
df_filtrado = df[mask_t1 | (~mask_excluir)].copy()

# Guardamos el resultado
df_filtrado.to_excel(OUTPUT_FILE, index=False)
print(f"✅ Archivo limpio guardado en: {OUTPUT_FILE}")
print(f"📊 Filas originales: {len(df)} → Filas finales: {len(df_filtrado)}")
