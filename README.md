# Money Recognition Tool (`MoneyDetectionTool`)

Browser-App mit **YOLO11** (ONNX) und **NiceGUI** zum Erkennen, Zählen und Umrechnen von Geldscheinen.  
**Team (5CHEL):** Mathias Kornschober & Dominik Praja

---

## Was kann die App?

- Erkennt mehrere Geldscheine gleichzeitig auf hochgeladenen Fotos oder über die Kamera (auch am Handy).
- Zählt jeden Schein nach Stückelung und zeigt ihn als SVG-Scheinstapel an.
- Rechnet Fremdwährungen anhand der EZB-Referenzkurse (Stand 14.12.2026: `1 € = 1,0754 USD = 0,83538 GBP`) in Euro um.
- Konfidenz-Slider (`10–90 %`) und Schalter zum Ein-/Ausblenden der Bounding-Boxes.

### Unterstützte Währungen (17 Klassen)

| Währung | Stückelungen | Klassen |
| :--- | :--- | :---: |
| **Euro (EUR)** | 5, 10, 20, 50, 100, 200 € | 6 |
| **US-Dollar (USD)** | 1, 2, 5, 10, 20, 50, 100 $ | 7 |
| **Britisches Pfund (GBP)** | 5, 10, 20, 50 £ | 4 |

---

## Anwendung starten (Windows / Linux / macOS)

Voraussetzung: Python 3 (getestet mit Python 3.12) und Git.

Das fertige Modell (`models/best.onnx`) liegt bereits im Repo und läuft per ONNX Runtime auf der CPU — es wird keine GPU zum Starten der App benötigt.

```bash
git clone https://github.com/KOFiblto/MoneyDetectionTool.git
cd MoneyDetectionTool
python -m venv .venv
```

Virtual Environment aktivieren:
- **Linux / macOS:** `source .venv/bin/activate`
- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **Windows (CMD):** `.venv\Scripts\activate.bat`

Abhängigkeiten installieren und starten:
```bash
pip install -r requirements.txt
python App/main.py
```
*(Wenn man nur die Web-App ohne Training-Tools starten will, reicht auch `pip install nicegui ultralytics onnxruntime pillow`.)*

Die Oberfläche öffnet sich im Browser unter `http://localhost:8080` (mit Zertifikat: `https://localhost:8080`).

### Kamera am Handy (HTTPS)

Browser geben die Kamera nur über HTTPS frei (am eigenen Rechner auch über `localhost`). Liegen `certs/cert.pem` und `certs/key.pem` im Projektordner, startet `App/main.py` automatisch mit HTTPS. So erzeugt man ein selbstsigniertes Zertifikat (die IP durch die des Rechners ersetzen, der die App ausführt):

- **Linux / macOS:**
  ```bash
  mkdir certs
  openssl req -x509 -newkey rsa:2048 -nodes -keyout certs/key.pem -out certs/cert.pem -days 365 -subj "/CN=MoneyRecognitionTool" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:192.168.0.10"
  ```
- **Windows:** in *Git Bash* (bringt `openssl` mit):
  ```bash
  mkdir certs
  MSYS_NO_PATHCONV=1 openssl req -x509 -newkey rsa:2048 -nodes -keyout certs/key.pem -out certs/cert.pem -days 365 -subj "/CN=MoneyRecognitionTool" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:192.168.0.10"
  ```

Danach die App neu starten, am Handy (im selben Netz) `https://<IP-des-Rechners>:8080` öffnen und die Zertifikatswarnung einmal bestätigen. Ohne Zertifikat funktioniert am Handy weiterhin **Bild hochladen**.

---

## Projektstruktur

```text
MoneyDetectionTool/
├── App/
│   ├── main.py                       # NiceGUI Web-Oberfläche
│   ├── detector.py                   # ONNX-Inferenz mit YOLO11 (CPU)
│   ├── camera.js                     # Browser-Kamera (getUserMedia)
│   └── notes.py                      # SVG-Scheinstapel
├── models/
│   └── best.onnx                     # Trainiertes 17-Klassen YOLO11s-Modell
├── docs/evaluation/                  # Plots der finalen Modell-Auswertung
├── ModelTraining/
│   ├── dataset/README.md             # Klassen, Quellen und Aufbau des Datensatzes
│   ├── dataset/build_dataset.py      # Füllt train/, valid/, test/ aus den Roboflow-ZIPs
│   ├── dataset/data.yaml             # Klassennamen und Ordner für das Training
│   └── training/
│       ├── train.py                  # Plattformneutrales Trainings-Skript (Linux/Windows)
│       └── Money_YOLO_Training.ipynb # Notebook für Daten-Check, Training & ONNX-Export
├── requirements.txt
└── README.md
```

---

## Daten & Training

### Datensätze & Aufteilung

Gesamt: **3.266 Bilder** — **Train: `2.573` (78,8 %) | Val: `392` (12,0 %) | Test (ungesehen): `301` (9,2 %)**

| Währung | Datensatz & Version (Roboflow Universe) | Lizenz | Train | Val | Test | Gesamt | Vorverarbeitung |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **EUR** | [euro-banknote-detection (v1)](https://universe.roboflow.com/currencybanknote/euro-banknote-detection/dataset/1) | Public Domain | 1.251 | 91 | 33 | 1.375 | `hand` entfernt, Front/Back zusammengeführt |
| **USD** | [bills-dataset (v4)](https://universe.roboflow.com/da-currency-recognition/bills-dataset/dataset/4) | CC BY 4.0 | 971 | 204 | 209 | 1.384 | Nur USD behalten, PHP herausgefiltert, max. 1280 px |
| **USD** | [dollar-bill-detection (v24-raw-images)](https://universe.roboflow.com/alex-hyams/dollar-bill-detection/dataset/24) | CC BY 4.0 | 240 | 75 | 44 | 359 | Polygone → BBoxes, Front/Back zusammengeführt, max. 1280 px |
| **GBP** | [gbp-currency-detection (v1)](https://universe.roboflow.com/gbp-currency-detection/gbp-currency-detection/dataset/1) | CC BY 4.0 | 111 | 22 | 15 | 148 | Klassennamen vereinheitlicht |
| **Gesamt** | | | **2.573** | **392** | **301** | **3.266** | |

<details>
<summary>Exakte Anzahl annotierter Geldscheine pro Klasse (Train / Val / Test)</summary>

| ID | Klasse | Train | Val | Test |
| :---: | :--- | :---: | :---: | :---: |
| 0 | `5eur` | 552 | 38 | 9 |
| 1 | `10eur` | 1.278 | 83 | 23 |
| 2 | `20eur` | 927 | 71 | 18 |
| 3 | `50eur` | 885 | 69 | 34 |
| 4 | `100eur` | 195 | 15 | 9 |
| 5 | `200eur` | 177 | 10 | 1 |
| 6 | `1usd` | 185 | 56 | 45 |
| 7 | `2usd` | 217 | 52 | 52 |
| 8 | `5usd` | 191 | 48 | 39 |
| 9 | `10usd` | 213 | 53 | 46 |
| 10 | `20usd` | 210 | 58 | 49 |
| 11 | `50usd` | 213 | 46 | 44 |
| 12 | `100usd` | 166 | 31 | 38 |
| 13 | `5gbp` | 30 | 5 | 4 |
| 14 | `10gbp` | 25 | 8 | 9 |
| 15 | `20gbp` | 32 | 4 | 1 |
| 16 | `50gbp` | 24 | 5 | 1 |

</details>

### Training starten (inkl. BULME AI-Server / Linux)

Trainiert wurde `yolo11s.pt` über 50 Epochen (`imgsz=640`, `batch=16`, `patience=10`) mit Perspektiv- und Winkel-Augmentierung (`perspective=0.001`, `degrees=60`, `shear=15`), damit Scheine auch aus schrägen Kamerawinkeln erkannt werden.

Zuerst die Bilder holen: die vier ZIPs von Roboflow laden ([Anleitung](ModelTraining/dataset/README.md#datensatz-aufbauen)), dann:

```bash
python ModelTraining/dataset/build_dataset.py
python ModelTraining/training/train.py
```
- Erkennt unter Linux (z. B. BULME AI-Server) automatisch GPU/CPU und trainiert direkt auf `ModelTraining/dataset/data.yaml`.
- Optionale Parameter: `--epochs`, `--batch`, `--workers`, `--device`, `--data`.
- *Hinweis für NVIDIA RTX 50-Serie (Blackwell `sm_120`):* PyTorch mit CUDA 13.0 installieren (`pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130`).

---

## Auswertung (Finales Modell `YOLO11s`)

- **Validation Set (392 Bilder):** `mAP@50 = 95,7 %` | `mAP@50-95 = 81,9 %` | `Precision = 97,4 %` | `Recall = 91,4 %` | `F1 = 0,94`
- **Test Set (301 ungesehene Bilder):** `mAP@50 = 91,5 %` | `mAP@50-95 = 78,3 %` | `Precision = 96,5 %` | `Recall = 87,2 %`
  - **EUR:** `5/10/50/100 €` bei `99,5 %` AP50, `20 €` bei `96,8 %` (`200 €`: im Test-Split nur 1 Bild, auf Val `70 %`)
  - **USD:** alle 7 Klassen zwischen `88,5 %` (`1 $`) und `97,5 %` (`20 $`) AP50
  - **GBP:** alle 4 Klassen (`5/10/20/50 £`) bei `99,5 %` AP50
- Keine Verwechslungen zwischen den 3 Währungen.

### Confusion Matrix (Normalized)
![Normalized Confusion Matrix](docs/evaluation/confusion_matrix_normalized.png)

### Trainings- & Validierungsverlauf
![Training Results](docs/evaluation/results.png)

### F1- & Precision-Recall-Kurve
![F1 Confidence Curve](docs/evaluation/BoxF1_curve.png)
![Precision Recall Curve](docs/evaluation/BoxPR_curve.png)

---

## Lessons Learned

### Was schief gegangen ist
- **Erster USD-Datensatz war unbrauchbar:** Unser erster USD-Datensatz von Roboflow war eigentlich ein Klassifikations-Datensatz, bei dem alle Scheine auf `224×224` gestreckt waren und einfach überall die gleiche Dummy-Box (`0.5 0.5 0.96 0.96`) hatten — und `20 $` fehlte komplett. Im Val-Set sah es trotzdem nach ~98 % Accuracy aus, aber in echt wurden Dollar entweder gar nicht erkannt oder als britische Pfund (GBP) erkannt. Erst als wir die Boxen und Bilder direkt angeschaut haben, ist es aufgefallen. Deshalb haben wir ihn durch Datensätze mit realitätsnäheren Aufnahmen ersetzt.
- **Halb gelabelte Datensätze:** Bei manchen Roboflow-Datensätzen liegen 6 Scheine am Tisch, aber nur 1 ist markiert. Wenn man sowas trainiert, lernt YOLO die anderen Scheine als Hintergrund zu ignorieren.
- **Langsames Training & VRAM-Falle:** Erstes Training lief über Google Drive (`G:\My Drive`) mit `workers=0` und dauerte über 70 Minuten, weil die GPU dauernd auf I/O gewartet hat. Danach haben wir `batch=24` auf einer 8 GB Laptop-GPU probiert — unter Windows crasht das nicht mit OOM, sondern lagert leise in den RAM über PCIe aus und wird ~20× langsamer (`6,8 s/it`). Mit lokalem Temp-Ordner, `workers=4` und `batch=16` lief es dann sauber durch.
- **Kamera nur über HTTPS:** Am Laptop lief die Kamera, am Handy erst mit Zertifikat, weil Browser sie sonst sperren.
- **Zu große Fotos:** Handyfotos sprengten das Nachrichtenlimit („message too long“). Jetzt verkleinert der Browser sie vor dem Senden.
- **Live-Erkennung war zu langsam:** Auf der CPU kam das Bild nur ruckelnd voran, deshalb sieht man jetzt die Kamera live und nimmt dann ein Foto auf.
- **Kennzahlen kritisch lesen:** Ein zweites Training mit denselben Daten lag im Test bei mAP@50 rund 5 Punkte höher. Fast alles davon kam von einem einzigen 200-€-Schein im Testset.

### Was wir beim nächsten Mal anders machen würden
- **Scope realistisch halten:** Ursprünglich wollten wir 5 Währungen (31 Klassen inkl. CHF, RON und 500 €). Am Ende war es viel besser, auf 3 Währungen (17 Klassen) zu fokussieren und dafür gute Daten zu haben (`500 €` raus weil kaum Daten/Umlauf, `2 $` rein weil im neuen Datensatz 217 gute Beispiele drin waren).
- **Von Anfang an mehrere Datensätze pro Währung kombinieren**, damit die Aufnahmen verschieden sind und das Modell nicht nur unter idealen Bedingungen funktioniert.
- **Datensätze immer zuerst visuell prüfen** (Boxen plotten, Bildgrößen & Klassenverteilung checken), bevor man stundenlang trainiert.
- **Mehr eigene Fotos machen**, vor allem für GBP und mit mehreren Scheinen gemischt am Tisch bei schlechterem Licht.
- **Wechselkurse live abfragen** (z. B. EZB-API mit Offline-Fallback statt fixer Kurse vom 14.12.2026).
- **Training von Anfang an lokal oder direkt am BULME AI-Server** laufen lassen, statt auf Google Drive.

---

## Lizenz

Dieses Projekt steht unter der [GNU AGPL-3.0](LICENSE) (kompatibel mit Ultralytics YOLO11).  
Die verwendeten Trainingsdatensätze stammen von Roboflow Universe (Public Domain / CC BY 4.0) und sind oben im Abschnitt **Daten & Training** verlinkt.
