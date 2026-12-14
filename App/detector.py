import os
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["PYTORCH_NVML_BASED_CUDA_CHECK"] = "1"

from PIL import Image
from ultralytics import YOLO

MODEL_PATH = Path(__file__).parent.parent / "models" / "best.onnx"
CONFIDENCE = 0.4  # Erkennungen unter 40 % werden ignoriert

EURO_CLASSES = [0, 1, 2, 3, 4, 5, 6]  # nur die Euroscheine (5eur bis 500eur)

model = YOLO(MODEL_PATH, task="detect")


def detect(image):
    small = image.copy()
    small.thumbnail((640, 640), Image.LANCZOS)
    result = model.predict(small, conf=CONFIDENCE, classes=EURO_CLASSES, agnostic_nms=True, device="cpu", verbose=False)[0]
    names = [result.names[int(number)] for number in result.boxes.cls]
    boxed = Image.fromarray(result.plot()[:, :, ::-1])  # Rahmen + Sicherheit (plot liefert BGR statt RGB)
    return names, boxed
