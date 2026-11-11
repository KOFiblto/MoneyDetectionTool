# Multi-Currency Banknote Dataset Directory

In diesem Verzeichnis liegen die Trainings-, Validierungs- und Testdaten für das YOLO11 Multi-Currency Modell.

## Unterstützte Währungen & Klassen
- **Euro (EUR):** `5eur`, `10eur`, `20eur`, `50eur`, `100eur`, `200eur`, `500eur`
- **US Dollar (USD):** `1usd`, `5usd`, `10usd`, `20usd`, `50usd`, `100usd`
- **British Pound (GBP):** `5gbp`, `10gbp`, `20gbp`, `50gbp`
- **Swiss Franc (CHF):** `10chf`, `20chf`, `50chf`, `100chf`, `200chf`

## Automatische Zusammenführung (Dataset Merger)
Wenn die einzelnen Roboflow-Zips für EUR, USD und GBP heruntergeladen wurden:
1. Lege die Zips in `downloads/` ab oder entpacke sie in Unterordner:
   - `dataset/raw/eur/`
   - `dataset/raw/usd/`
   - `dataset/raw/gbp/`
2. Starte das Merge-Skript `merge_datasets.py`, um sie mit einheitlichen Klassennamen und Bounding-Boxes in `dataset/train/`, `dataset/valid/` und `data.yaml` zusammenzuführen.
