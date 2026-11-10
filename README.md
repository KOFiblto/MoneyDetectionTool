# Money Detection Tool (MoneyRecognitionTool)

Individuelle Browser-Anwendung zur Erkennung, Zählung und Wertberechnung von Geldscheinen mittels **YOLO11** und **NiceGUI** in Python.

**Projektteam (5CHEL):** Mathias Kornschober & Dominik Praja

---

## Projektübersicht & Tech-Stack

* **Deep Learning Framework:** PyTorch & Ultralytics YOLO11 (`yolo11s.pt` / `yolo11n.pt`)
* **Computer Vision & Image Processing:** OpenCV, Matplotlib, Pillow
* **Hardware-Beschleunigung:** NVIDIA CUDA (RTX 50-Series / Blackwell `sm_120` via CUDA 13.0, sowie RTX 30/40-Series via CUDA 12.x)
* **Frontend:** NiceGUI (Python Browser-UI)
* **Dataset Management:** Roboflow Universe (EUR, USD, GBP, CHF, RON)
* **Währungsumrechnung:** EZB-Referenzkurse via Frankfurter API

---

## Verzeichnisstruktur

```text
MoneyDetectionTool/
├── .gitignore
├── requirements.txt
├── README.md
└── ModelTraining/
    ├── dataset/
    │   ├── README.md               # Anleitung zum Datensatz-Download
    │   ├── download_dataset.py     # Download- & Validierungs-Skript
    │   └── data.yaml               # YOLO Datensatz-Konfiguration
    └── training/
        └── Money_YOLO_Training.ipynb # End-to-End Trainings- & Evaluations-Notebook
```

---

## Schnellanleitung zur Einrichtung (Setup Guide für Teammitglieder & Agents)

### 1. Repository klonen & Virtual Environment anlegen
```bash
git clone https://github.com/KOFiblto/MoneyDetectionTool.git
cd MoneyDetectionTool
python -m venv .venv
```

**Virtual Environment aktivieren:**
* Windows (PowerShell):
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
* Windows (CMD):
  ```cmd
  .venv\Scripts\activate.bat
  ```
* Linux / macOS:
  ```bash
  source .venv/bin/activate
  ```

---

### 2. Abhängigkeiten installieren (`requirements.txt`)

Die Datei `requirements.txt` ist bereits so konfiguriert, dass sie alle nötigen Pakete inkl. GPU-Unterstützung installiert:

```bash
pip install -r requirements.txt
```

> **GPU-Hinweis für Teammitglieder je nach Grafikkarte:**
> * **NVIDIA RTX 50-Serie (RTX 5070/5080/5090 - Blackwell `sm_120`):**
>   ```bash
>   pip install torch==2.14.1+cu130 torchvision==0.29.1+cu130 --index-url https://download.pytorch.org/whl/cu130
>   ```
> * **NVIDIA RTX 30/40-Serie (RTX 3060, 4070, etc. - Ampere / Ada Lovelace):**
>   ```bash
>   pip install torch==2.14.1+cu126 torchvision==0.29.1+cu126 --index-url https://download.pytorch.org/whl/cu126
>   ```
> * **CPU (ohne dedizierte NVIDIA GPU):**
>   ```bash
>   pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
>   ```

---

### 3. Jupyter-Kernel registrieren

Damit das Notebook `Money_YOLO_Training.ipynb` in VS Code oder Jupyter direkt die `.venv` als Kernel nutzt:
```bash
python -m ipykernel install --user --name moneydetection-venv --display-name "Python (MoneyDetection .venv)"
```

---

### 4. Datensatz beschaffen
1. Siehe Anleitung in [`ModelTraining/dataset/README.md`](ModelTraining/dataset/README.md)
2. Datensatz für Euro von Roboflow herunterladen (Format *YOLOv11*) und in `ModelTraining/dataset/` entpacken.
3. Struktur überprüfen:
   ```bash
   python ModelTraining/dataset/download_dataset.py --verify
   ```

---

### 5. Modell trainieren
Notebook öffnen:
`ModelTraining/training/Money_YOLO_Training.ipynb`
* Führt GPU-Check, Datensatz-Prüfung, YOLO11-Training mit 4-Punkt-Perspektiv-Augmentierung, Evaluation und automatische Geldbetrag-Berechnung durch.
