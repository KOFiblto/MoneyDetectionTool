import os
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["PYTORCH_NVML_BASED_CUDA_CHECK"] = "1"
os.environ["YOLO_AUTOINSTALL"] = "false"  # Ultralytics soll nie von selbst Pakete nachinstallieren

from PIL import Image
from ultralytics import YOLO

MODEL_PATH = max((Path(__file__).parent.parent / "models").glob("best*.onnx"))  # best.onnx oder das neueste best_<Datum>.onnx aus dem Training
CONFIDENCE = 0.4  # Standard: Erkennungen unter 40 % werden ignoriert (in der Oberfläche einstellbar)

model = YOLO(MODEL_PATH, task="detect")


def detect(image, confidence=CONFIDENCE):
    small = image.copy()
    small.thumbnail((640, 640), Image.LANCZOS)
    result = model.predict(small, conf=confidence, agnostic_nms=True, device="cpu", verbose=False)[0]
    names = [result.names[int(number)] for number in result.boxes.cls]
    boxed = Image.fromarray(result.plot()[:, :, ::-1])  # Rahmen + Sicherheit (plot liefert BGR statt RGB)
    return names, boxed
