# Transportation Analytics Toolkit

This repository contains a set of tools designed to clean, enrich, and visualize transportation data. It includes Python scripts for processing route descriptions and converting GPS coordinates into postal information, as well as a Power BI report for heatmap-based operational analysis.

---

## 📂 Project Contents

### 1. `RutasUnicas.py` :contentReference[oaicite:0]{index=0}  
Cleans and filters route descriptions from an Excel file by removing unwanted labels (e.g., T2–T10, Dominical) and retaining valid entries such as T1.  
**Features:**
- Text normalization  
- Exclusion mask for unwanted patterns  
- Final export to a cleaned Excel file  

---

### 2. `coo_to_cp.py` :contentReference[oaicite:1]{index=1}  
A robust geocoding script that enriches GPS coordinates using the Google Maps API.  
**Features:**
- Reverse geocoding (lat/lon → postal code, municipality, neighborhood)  
- Caching system to reduce API calls  
- Automatic checkpoints for crash-safe processing  
- Exponential backoff to handle rate limits  
- Atomic Excel saving to avoid file corruption  

---

### 3. Power BI Report (`Heatmap Arranques.pbix`)  
Visualizes operational activity using a geographic heatmap.  
**Highlights:**
- Route activity distribution  
- Geographic clusters  
- Operational hotspots for decision-making  

---

## 🚀 Getting Started

### Requirements
- Python 3.9+  
- `pandas`, `requests`, `openpyxl`  
- Valid Google Maps Geocoding API Key  

Install dependencies:
```bash
pip install pandas requests openpyxl
▶️ Running the Scripts
Clean Route Descriptions
bash
Copiar código
python RutasUnicas.py
Convert Coordinates to Postal Information
Update your API key inside the script, then run:

bash
Copiar código
python coo_to_cp.py
📊 Power BI
Open Heatmap Arranques.pbix in Power BI Desktop to explore the operational heatmap.

📧 Contact
For questions or improvements, feel free to open an issue or contact the project maintainer.