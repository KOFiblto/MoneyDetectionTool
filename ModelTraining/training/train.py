"""
Fast Windows-optimized YOLO11 training script for MoneyDetectionTool.

Why this script is much faster than training inside Jupyter on Windows:
1. Mirrors the dataset from Google Drive to a local SSD folder
   (C:/Temp/MoneyDetectionDataset), eliminating slow virtual-filesystem I/O.
2. Uses multiple CPU worker processes (workers=4) via `if __name__ == "__main__":`
   so Mosaic, 4-point perspective, rotation, and shear augmentations run in
   parallel while keeping the RTX 5070 fully fed.
3. Keeps cache=False intentionally: on Windows (spawn multiprocessing),
   cache='ram' + workers > 0 pickles gigabytes of decoded images into every
   worker and can stall or crash. Reading from local NVMe lets the Windows OS
   page cache hold the ~300 MB of JPEGs in RAM automatically across workers.

Outputs are written directly to ModelTraining/runs/train_<timestamp>/ so
Cells 8-10 of Money_YOLO_Training.ipynb pick up the new run automatically.
"""

import argparse
import shutil
import time
from datetime import datetime
from pathlib import Path

import yaml


SCRIPT_DIR = Path(__file__).resolve().parent
MODEL_TRAINING_DIR = SCRIPT_DIR.parent
SRC_DATASET_DIR = MODEL_TRAINING_DIR / "dataset"
LOCAL_DATASET_DIR = Path(r"C:\Temp\MoneyDetectionDataset")
RUNS_DIR = MODEL_TRAINING_DIR / "runs"


def sync_dataset_to_local(src_dir: Path, dst_dir: Path) -> Path:
    """
    Incrementally mirrors train/{images,labels} and valid/{images,labels}
    from Google Drive to local SSD, removing stale files and writing a local
    data.yaml with exact nc/names from the source config.
    """
    src_yaml = src_dir / "data.yaml"
    if not src_yaml.exists():
        raise FileNotFoundError(f"Source data.yaml not found at: {src_yaml}")

    t0 = time.time()
    copied = 0
    skipped = 0
    removed = 0

    for split in ("train", "valid"):
        for sub in ("images", "labels"):
            src_sub = src_dir / split / sub
            dst_sub = dst_dir / split / sub
            if not src_sub.exists():
                raise FileNotFoundError(f"Missing dataset folder: {src_sub}")
            dst_sub.mkdir(parents=True, exist_ok=True)

            src_files = {p.name: p for p in src_sub.iterdir() if p.is_file()}

            # Remove stale files in local mirror (also cleans old labels.cache if outside sub)
            for existing in list(dst_sub.iterdir()):
                if existing.is_file() and existing.name not in src_files:
                    existing.unlink()
                    removed += 1

            # Copy new or size-changed files
            for name, src_file in src_files.items():
                dst_file = dst_sub / name
                if dst_file.exists() and dst_file.stat().st_size == src_file.stat().st_size:
                    skipped += 1
                    continue
                shutil.copy2(src_file, dst_file)
                copied += 1

    # Remove stale cache files in mirror splits if any labels changed
    if copied > 0:
        for split in ("train", "valid"):
            cache_file = dst_dir / split / "labels.cache"
            if cache_file.exists():
                cache_file.unlink()

    with open(src_yaml, "r", encoding="utf-8") as f:
        meta = yaml.safe_load(f)

    local_yaml = dst_dir / "data.yaml"
    local_meta = {
        "path": dst_dir.as_posix(),
        "train": "train/images",
        "val": "valid/images",
        "nc": meta["nc"],
        "names": meta["names"],
    }
    with open(local_yaml, "w", encoding="utf-8") as f:
        yaml.safe_dump(local_meta, f, sort_keys=False)

    print(
        f"[sync] {dst_dir} ready in {time.time() - t0:.1f}s "
        f"(copied={copied}, unchanged={skipped}, removed={removed})"
    )
    return local_yaml


def send_notification(title: str, message: str) -> None:
    """Sends a native Windows toast notification (best-effort)."""
    try:
        from windows_toasts import Toast, WindowsToaster

        toaster = WindowsToaster("Money Detection")
        toast = Toast()
        toast.text_fields = [title, message]
        toaster.show_toast(toast)
        print(f"Notification sent: {title} - {message}")
    except Exception as e:
        print("Could not send notification:", e)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fast multi-worker YOLO11 training script for MoneyDetectionTool."
    )
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs (default: 50)")
    parser.add_argument("--batch", type=int, default=16, help="Batch size (default: 16, stays under 8 GB WDDM VRAM limit)")
    parser.add_argument("--workers", type=int, default=4, help="CPU dataloader workers (default: 4)")
    parser.add_argument("--imgsz", type=int, default=640, help="Training image size (default: 640)")
    parser.add_argument("--patience", type=int, default=10, help="Early stopping patience (default: 10)")
    parser.add_argument("--no-sync", action="store_true", help="Skip syncing dataset to C:\\Temp\\MoneyDetectionDataset")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    import torch
    from ultralytics import YOLO

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not available! Aborting fast GPU training.")
    print(f"[gpu] {torch.cuda.get_device_name(0)} (PyTorch {torch.__version__})")

    local_yaml = LOCAL_DATASET_DIR / "data.yaml"
    if args.no_sync:
        if not local_yaml.exists():
            raise FileNotFoundError(
                f"--no-sync was passed, but {local_yaml} does not exist. Run without --no-sync first."
            )
        print(f"[sync] Skipped (--no-sync). Using {local_yaml}")
    else:
        local_yaml = sync_dataset_to_local(SRC_DATASET_DIR, LOCAL_DATASET_DIR)

    local_weights = SCRIPT_DIR / "yolo11s.pt"
    model_name = str(local_weights) if local_weights.exists() else "yolo11s.pt"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_name = f"train_{timestamp}"
    RUNS_DIR.mkdir(parents=True, exist_ok=True)

    print(
        f"[train] Starting {run_name} | model={model_name} | "
        f"epochs={args.epochs} | batch={args.batch} | imgsz={args.imgsz} | "
        f"workers={args.workers} | patience={args.patience}"
    )

    model = YOLO(model_name)
    model.train(
        data=str(local_yaml),
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        device="0",
        workers=args.workers,
        cache=False,              # OS page cache handles local NVMe reads cleanly across workers
        patience=args.patience,   # Early stopping
        project=str(RUNS_DIR),
        name=run_name,
        exist_ok=False,           # Never overwrite previous runs
        # Augmentations matching Money_YOLO_Training.ipynb
        perspective=0.001,        # 4-point distortion
        degrees=60.0,             # Rotation up to +/- 60 deg
        shear=15.0,               # Tilt / shear up to +/- 15 deg
        scale=0.5,
        fliplr=0.5,
        plots=True,
    )

    print(f"[done] Training finished. Results saved to: {RUNS_DIR / run_name}")
    send_notification("Training Finished!", f"Model run {run_name} completed.")


if __name__ == "__main__":
    main()
