"""Crash-safe checkpoints, shared by every training script.

save()  writes to a temporary file first and only then swaps it in, keeping the previous checkpoint as
        <name>_prev.pt. A crash or Colab disconnect in the middle of a save (which can happen on Google Drive)
        leaves the last good checkpoint untouched.
load()  reads the checkpoint, or the _prev copy if the newest one is damaged, or returns None if there is neither.
        If files exist but none can be read (a Drive hiccup, usually) it stops instead of quietly starting over.
run_info() records what each run used (settings, device, library versions, start time) next to its checkpoints,
        so a result can always be traced back to how it was made.
"""
import json
import platform
import time
from pathlib import Path

import torch


def prev_path(path: Path) -> Path:
    return path.with_name(path.stem + "_prev" + path.suffix)


def save(obj, path: Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    torch.save(obj, tmp)
    if path.exists():
        path.replace(prev_path(path))
    tmp.replace(path)


def load(path: Path, map_location="cpu"):
    for p in (Path(path), prev_path(Path(path))):
        if p.exists():
            try:
                return torch.load(p, map_location=map_location, weights_only=False)
            except Exception as e:                                  # damaged file: try the backup
                print(f"WARNING: could not read {p.name} ({type(e).__name__}); trying the backup")
    if any(p.exists() for p in (Path(path), prev_path(Path(path)))):
        raise RuntimeError(f"{path} exists but cannot be read. Wait a minute and rerun (Google Drive may still be "
                           "syncing); to start this stage over instead, use --fresh")
    return None


def run_info(folder: Path, name: str, **extra):
    info = {"script": name, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "python": platform.python_version(),
            "torch": torch.__version__, "machine": platform.platform(),
            "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else
            ("Apple GPU (MPS)" if torch.backends.mps.is_available() else "none"), **extra}
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "run_history.jsonl", "a") as f:
        f.write(json.dumps(info, default=str) + "\n")
