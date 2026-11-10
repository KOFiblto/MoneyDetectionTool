"""
Roboflow Dataset Downloader & Validator for Banknote Recognition.
Supports downloading EUR, USD, GBP, CHF, RON datasets in YOLOv11/v8 format.
"""

import os
import sys
import yaml
from pathlib import Path

DATASET_DIR = Path(__file__).parent.resolve()

DATASET_CONFIGS = {
    "euro": {
        "workspace": "klaus",
        "project": "euro-bntfv",
        "version": 1,
        "classes": ["5", "10", "20", "50", "100", "200", "500"],
        "url": "https://universe.roboflow.com/klaus/euro-bntfv"
    },
    "usd": {
        "workspace": "first-wrckx",
        "project": "usd-money-j2obj",
        "version": 1,
        "classes": ["1", "5", "10", "20", "50", "100"],
        "url": "https://universe.roboflow.com/first-wrckx/usd-money-j2obj"
    },
    "gbp": {
        "workspace": "gbp-currency-detection",
        "project": "gbp-currency-detection",
        "version": 1,
        "classes": ["5", "10", "20", "50"],
        "url": "https://universe.roboflow.com/gbp-currency-detection/gbp-currency-detection"
    }
}


def download_with_roboflow(target_currency: str = "euro", api_key: str = None):
    """
    Downloads dataset via official roboflow Python SDK.
    Requires free Roboflow API key.
    """
    try:
        from roboflow import Roboflow
    except ImportError:
        print("[!] Package 'roboflow' is not installed. Run: pip install roboflow")
        return

    api_key = api_key or os.environ.get("ROBOFLOW_API_KEY")
    if not api_key:
        print("\n" + "=" * 60)
        print(" [INFO] Kein Roboflow API-Key gefunden!")
        print(" Du hast zwei einfache Moeglichkeiten:")
        print(" 1) API-Key eingeben:")
        print("    python download_dataset.py --api-key DEIN_KEY")
        print(" 2) Manueller 1-Klick-Download (Empfohlen, kein Key noetig):")
        cfg = DATASET_CONFIGS.get(target_currency, DATASET_CONFIGS["euro"])
        print(f"    a. Oeffne im Browser: {cfg['url']}")
        print("    b. Klicke auf 'Download Dataset' -> Format 'YOLOv11' (oder YOLOv8)")
        print(f"    c. Entpacke den Inhalt (data.yaml, train, val, test) direkt in:")
        print(f"       {DATASET_DIR}")
        print("=" * 60 + "\n")
        return

    cfg = DATASET_CONFIGS.get(target_currency.lower())
    if not cfg:
        print(f"[!] Unbekannte Waehrung: {target_currency}. Erlaubt: {list(DATASET_CONFIGS.keys())}")
        return

    print(f"[*] Lade Datensatz '{target_currency}' herunter via Roboflow...")
    rf = Roboflow(api_key=api_key)
    project = rf.workspace(cfg["workspace"]).project(cfg["project"])
    version = project.version(cfg["version"])
    version.download("yolo11", location=str(DATASET_DIR))
    print(f"[+] Download abgeschlossen in: {DATASET_DIR}")


def verify_dataset_structure():
    """Checks if dataset files are in place and outputs class information."""
    data_yaml = DATASET_DIR / "data.yaml"
    if not data_yaml.exists():
        print(f"[-] 'data.yaml' nicht in {DATASET_DIR} gefunden.")
        return False

    with open(data_yaml, "r", encoding="utf-8") as f:
        meta = yaml.safe_load(f)

    print("[+] data.yaml erfolgreich geladen:")
    print(f"    Klassen ({len(meta.get('names', []))}): {meta.get('names')}")
    print(f"    Train: {meta.get('train')}")
    print(f"    Val:   {meta.get('val')}")
    return True


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Banknote Dataset Downloader")
    parser.add_argument("--currency", default="euro", choices=["euro", "usd", "gbp"], help="Waehrung auswaehlen")
    parser.add_argument("--api-key", default=None, help="Roboflow API Key")
    parser.add_argument("--verify", action="store_true", help="Prueft ob der Datensatz existiert")
    args = parser.parse_args()

    if args.verify or (DATASET_DIR / "data.yaml").exists():
        verify_dataset_structure()
    else:
        download_with_roboflow(args.currency, args.api_key)
