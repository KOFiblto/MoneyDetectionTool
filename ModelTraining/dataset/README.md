# Multi-Currency Banknote Dataset Directory

In diesem Verzeichnis liegen die Trainings-, Validierungs- und Testdaten für das YOLO11-Modell (`17` Klassen, insgesamt `3.266` Bilder: `2.573` Train / `392` Val / `301` Test).

## Unterstützte Währungen & Klassen (IDs 0–16)
- **Euro (EUR, 0–5):** `5eur`, `10eur`, `20eur`, `50eur`, `100eur`, `200eur`
- **US-Dollar (USD, 6–12):** `1usd`, `2usd`, `5usd`, `10usd`, `20usd`, `50usd`, `100usd`
- **Britisches Pfund (GBP, 13–16):** `5gbp`, `10gbp`, `20gbp`, `50gbp`

## Verwendete Quellen (Roboflow Universe, YOLOv11-Export)
- **EUR:** [euro-banknote-detection (v1)](https://universe.roboflow.com/currencybanknote/euro-banknote-detection/dataset/1) — 1.251 Train / 91 Val / 33 Test
- **USD:** [bills-dataset (v4)](https://universe.roboflow.com/da-currency-recognition/bills-dataset/dataset/4) (nur USD, PHP entfernt) — 971 Train / 204 Val / 209 Test
- **USD:** [dollar-bill-detection (v24-raw-images)](https://universe.roboflow.com/alex-hyams/dollar-bill-detection/dataset/24) (Polygone → BBoxes) — 240 Train / 75 Val / 44 Test
- **GBP:** [gbp-currency-detection (v1)](https://universe.roboflow.com/gbp-currency-detection/gbp-currency-detection/dataset/1) — 111 Train / 22 Val / 15 Test
