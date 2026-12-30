"""
Platform-neutral YOLO11 training script for MoneyDetectionTool.
Works on Linux (e.g. BULME AI-Server), Windows, and macOS.

- On Linux/macOS (or with --no-sync): trains directly on ModelTraining/dataset/
  using a dynamically resolved data.yaml (so stale Windows paths in data.yaml
  never break Linux runs).
- On Windows when running from a slow virtual drive (e.g. Google Drive):
  incrementally mirrors train/ and valid/ to a local temp SSD folder so the
  GPU does not stall on cloud I/O.

Results are written to ModelTraining/runs/train_<timestamp>/.
"""

import argparse
import platform
import shutil
import tempfile
import time
from datetime import datetime
from pathlib import Path

import yaml


SCRIPT_DIR = Path(__file__).resolve().parent
MODEL_TRAINING_DIR = SCRIPT_DIR.parent
SRC_DATASET_DIR = MODEL_TRAINING_DIR / "dataset"
LOCAL_MIRROR_DIR = Path(tempfile.gettempdir()) / "MoneyDetectionDataset"
RUNS_DIR = MODEL_TRAINING_DIR / "runs"


def write_resolved_yaml(dataset_dir: Path, src_yaml: Path, out_yaml: Path) -> Path:
    """Writes a data.yaml with an OS-valid absolute path for the current machine."""
    with open(src_yaml, "r", encoding="utf-8") as f:
        meta = yaml.safe_load(f)

    resolved = {
        "path": dataset_dir.resolve().as_posix(),
        "train": "train/images",
        "val": "valid/images",
        "nc": meta["nc"],
        "names": meta["names"],
    }
    if (dataset_dir / "test" / "images").exists():
        resolved["test"] = "test/images"

    with open(out_yaml, "w", encoding="utf-8") as f:
        yaml.safe_dump(resolved, f, sort_keys=False)
    return out_yaml


def sync_dataset_to_local(src_dir: Path, dst_dir: Path) -> Path:
    """Incrementally mirrors train/ and valid/ to local temp storage (useful on Windows/Google Drive)."""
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

            for existing in list(dst_sub.iterdir()):
                if existing.is_file() and existing.name not in src_files:
                    existing.unlink()
                    removed += 1

            for name, src_file in src_files.items():
                dst_file = dst_sub / name
                if dst_file.exists() and dst_file.stat().st_size == src_file.stat().st_size:
                    skipped += 1
                    continue
                shutil.copy2(src_file, dst_file)
                copied += 1

    if copied > 0:
        for split in ("train", "valid"):
            cache_file = dst_dir / split / "labels.cache"
            if cache_file.exists():
                cache_file.unlink()

    local_yaml = write_resolved_yaml(dst_dir, src_yaml, dst_dir / "data.yaml")
    print(
        f"[sync] {dst_dir} ready in {time.time() - t0:.1f}s "
        f"(copied={copied}, unchanged={skipped}, removed={removed})"
    )
    return local_yaml


def send_notification(title: str, message: str) -> None:
    """Sends a Windows toast notification if available (silently skipped on Linux/macOS)."""
    if platform.system() != "Windows":
        return
    try:
        from windows_toasts import Toast, WindowsToaster

        toaster = WindowsToaster("Money Detection")
        toast = Toast()
        toast.text_fields = [title, message]
        toaster.show_toast(toast)
    except Exception:
        pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Platform-neutral YOLO11 training script for MoneyDetectionTool."
    )
    parser.add_argument("--data", type=Path, default=SRC_DATASET_DIR, help="Path to dataset directory")
    parser.add_argument("--model", type=str, default=None, help="Base YOLO weights (default: yolo11s.pt)")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs (default: 50)")
    parser.add_argument("--batch", type=int, default=16, help="Batch size (default: 16)")
    parser.add_argument("--workers", type=int, default=4, help="Dataloader workers (default: 4)")
    parser.add_argument("--imgsz", type=int, default=640, help="Training image size (default: 640)")
    parser.add_argument("--patience", type=int, default=10, help="Early stopping patience (default: 10)")
    parser.add_argument("--device", type=str, default=None, help="Device: '0', 'cpu', etc. (default: auto)")
    parser.add_argument("--local-mirror", action="store_true", help="Force mirroring dataset to local temp dir")
    parser.add_argument("--no-sync", action="store_true", help="Disable mirroring and train directly on --data")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    import torch
    from ultralytics import YOLO

    if args.device is not None:
        device = args.device
    elif torch.cuda.is_available():
        device = "0"
    else:
        device = "cpu"

    if device != "cpu" and torch.cuda.is_available():
        print(f"[gpu] {torch.cuda.get_device_name(0)} (PyTorch {torch.__version__})")
    else:
        print(f"[cpu] Running on CPU (PyTorch {torch.__version__})")

    dataset_dir = args.data.resolve()
    src_yaml = dataset_dir / "data.yaml"
    if not src_yaml.exists():
        raise FileNotFoundError(
            f"Dataset config not found at {src_yaml}. "
            "Place the YOLO dataset (train/, valid/, data.yaml) in ModelTraining/dataset/ first."
        )

    # Mirror to local temp only on Windows non-C drives (e.g. Google Drive) or when --local-mirror is passed
    is_windows_remote = platform.system() == "Windows" and dataset_dir.drive.upper() != "C:"
    use_mirror = (args.local_mirror or is_windows_remote) and not args.no_sync

    if use_mirror:
        train_yaml = sync_dataset_to_local(dataset_dir, LOCAL_MIRROR_DIR)
    else:
        train_yaml = write_resolved_yaml(
            dataset_dir, src_yaml, Path(tempfile.gettempdir()) / "moneydetection_data_resolved.yaml"
        )
        print(f"[data] Training directly on {dataset_dir} (yaml: {train_yaml})")

    if args.model:
        model_name = args.model
    else:
        local_weights = SCRIPT_DIR / "yolo11s.pt"
        model_name = str(local_weights) if local_weights.exists() else "yolo11s.pt"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_name = f"train_{timestamp}"
    RUNS_DIR.mkdir(parents=True, exist_ok=True)

    print(
        f"[train] Starting {run_name} | os={platform.system()} | device={device} | "
        f"model={model_name} | epochs={args.epochs} | batch={args.batch} | "
        f"imgsz={args.imgsz} | workers={args.workers} | patience={args.patience}"
    )

    model = YOLO(model_name)
    model.train(
        data=str(train_yaml),
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        device=device,
        workers=args.workers,
        cache=False,
        patience=args.patience,
        project=str(RUNS_DIR),
        name=run_name,
        exist_ok=False,
        perspective=0.001,
        degrees=60.0,
        shear=15.0,
        scale=0.5,
        fliplr=0.5,
        plots=True,
    )

    print(f"[done] Training finished. Results saved to: {RUNS_DIR / run_name}")
    send_notification("Training Finished!", f"Model run {run_name} completed.")


if __name__ == "__main__":
    main()
