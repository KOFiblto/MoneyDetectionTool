# Banknote Dataset Directory

In diesem Ordner liegen die Trainings-, Validierungs- und Testdaten für das YOLO-Modell.

## Struktur (YOLO-Format)
Wenn der Datensatz entpackt oder heruntergeladen wurde, sieht die Struktur so aus:

```text
dataset/
├── data.yaml            # Klassennamen & Pfade zu den Bildern
├── train/
│   ├── images/         # Trainingsbilder (.jpg, .png)
│   └── labels/         # YOLO-Bounding-Boxen (.txt)
├── valid/
│   ├── images/
│   └── labels/
└── test/               # Optional
    ├── images/
    └── labels/
```

## Datensatz beschaffen

### Option 1: Schneller 1-Klick-Download (Empfohlen)
1. Besuche den Roboflow-Link für Euro:
   **https://universe.roboflow.com/klaus/euro-bntfv**
2. Klicke oben rechts auf **"Download Dataset"**.
3. Wähle als Format: **YOLOv11** (oder **YOLOv8**).
4. Lade die `.zip` herunter und entpacke sie direkt hier in den Ordner `ModelTraining/dataset/`.

### Option 2: Automatischer Download per Skript (mit Roboflow API-Key)
```bash
python download_dataset.py --currency euro --api-key DEIN_KEY
```
