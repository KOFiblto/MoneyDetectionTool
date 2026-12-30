# Money Detection Tool (MoneyRecognitionTool)

Individuelle Browser-Anwendung zur Erkennung, Zählung und Wertberechnung von Geldscheinen mittels **YOLO11** (ONNX) und **NiceGUI** in Python.

**Projektteam (5CHEL):** Mathias Kornschober & Dominik Praja

---

## Projektübersicht & Tech-Stack

* **Deep Learning & Inferenz:** PyTorch, Ultralytics **YOLO11s** (`models/best.onnx`, CPU-Inferenz via ONNX Runtime)
* **Frontend:** **NiceGUI** (Python Browser-UI mit Bild-Upload, Live-Kamera, SVG-Scheinstapeln, Konfidenz-Slider & Bounding-Box-Anzeige)
* **Computer Vision:** OpenCV, Pillow, Matplotlib
* **Hardware-Beschleunigung (Training):** NVIDIA CUDA 13.0 (RTX 5070 Laptop GPU / Blackwell `sm_120`)
* **Währungsumrechnung:** EZB-Referenzkurse (Stand 14.12.2026: `1 € = 1,0754 USD = 0,83538 GBP`)

### Unterstützte Währungen (17 Klassen)

| Währung | Stückelungen | Klassen |
| :--- | :--- | :---: |
| **Euro (EUR)** | 5, 10, 20, 50, 100, 200 € | 6 |
| **US-Dollar (USD)** | 1, 2, 5, 10, 20, 50, 100 $ | 7 |
| **Britisches Pfund (GBP)** | 5, 10, 20, 50 £ | 4 |

### Modell-Performance (`YOLO11s`, 50 Epochen, 2.573 Train / 392 Val / 301 Test Bilder)

* **Validation Set (392 Bilder):** `mAP@50 = 95,7 %` | `mAP@50-95 = 81,9 %` | `Precision = 97,4 %` | `Recall = 91,4 %` | `F1 = 0,94`
* **Unseen Test Set (301 Bilder):** `mAP@50 = 91,5 %` | `mAP@50-95 = 78,3 %` | `Precision = 96,5 %` | `Recall = 87,2 %`
* **Keine Verwechslung zwischen Währungen** (EUR, USD, GBP werden sauber getrennt).

---

## Verzeichnisstruktur

```text
MoneyDetectionTool/
├── .gitignore
├── requirements.txt
├── README.md
├── App/
│   ├── main.py                      # NiceGUI Web-Anwendung (Upload, Live-Kamera, Summenrechner)
│   ├── detector.py                  # ONNX YOLO11 Inferenz-Wrapper (CPU)
│   ├── camera.js                    # Browser-Kamera-Integration (getUserMedia)
│   └── notes.py                     # SVG-Scheinstapel-Visualisierung
├── models/
│   └── best.onnx                    # Fertig trainiertes 17-Klassen YOLO11s-Modell
└── ModelTraining/
    ├── dataset/
    │   └── README.md                # Übersicht der Währungen & Datensätze
    └── training/
        ├── Money_YOLO_Training.ipynb # Trainings-, Evaluations- & Export-Notebook
        └── train.py                 # Schnelles Windows-Multi-Worker-Trainingsskript
```

---

## Anwendung starten (Quickstart)

### 1. Repository klonen & Virtual Environment anlegen
```bash
git clone https://github.com/KOFiblto/MoneyDetectionTool.git
cd MoneyDetectionTool
python -m venv .venv
```

**Virtual Environment aktivieren:**
* Windows (PowerShell): `.venv\Scripts\Activate.ps1`
* Windows (CMD): `.venv\Scripts\activate.bat`
* Linux / macOS: `source .venv/bin/activate`

### 2. Abhängigkeiten installieren
* **Für die Web-App (CPU reicht, da `models/best.onnx` auf CPU läuft):**
  ```bash
  pip install nicegui ultralytics onnxruntime pillow
  ```
* **Vollständige Umgebung inkl. Training (`requirements.txt`):**
  ```bash
  pip install -r requirements.txt
  ```
  *(Für RTX 30/40-Serie ggf. `torch`/`torchvision` mit `--index-url https://download.pytorch.org/whl/cu126`, ohne GPU mit `--index-url https://download.pytorch.org/whl/cpu`.)*

### 3. Web-Anwendung starten
```bash
python App/main.py
```
Die Anwendung öffnet sich im Browser (standardmäßig unter `http://localhost:8080`). Das vortrainierte Modell `models/best.onnx` wird automatisch geladen.

> **Hinweis zur Handy-Kamera (HTTPS):** Falls ein selbstsigniertes Zertifikat unter `certs/cert.pem` und `certs/key.pem` liegt, startet `App/main.py` automatisch mit HTTPS, sodass die Smartphone-Kamera im LAN genutzt werden kann.

---

## Modell neu trainieren (optional)

1. Datensätze (EUR, USD, GBP im YOLOv11-Format) nach `ModelTraining/dataset/` legen (siehe [`ModelTraining/dataset/README.md`](ModelTraining/dataset/README.md)).
2. Schnelltraining auf Windows mit lokalem SSD-Mirror und Multi-Core-Augmentierung:
   ```powershell
   .venv\Scripts\python.exe ModelTraining\training\train.py
   ```
3. Auswertung, Konfusionsmatrix und ONNX-Export in [`ModelTraining/training/Money_YOLO_Training.ipynb`](ModelTraining/training/Money_YOLO_Training.ipynb) (Zellen 8–10).
