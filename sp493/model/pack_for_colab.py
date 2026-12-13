"""Bundle everything training needs into one file for Colab: upload it to Google Drive > Georgetown Research >
model_training (see colab_train.ipynb).

Contents (paths kept, so the scripts run unchanged after unpacking):
  sp493/model/*.py, out/tokenizer.json                    the code and tokenizer
  out/windows/ (ids.u16, meta.csv.gz, info.json, section.npy)  the 5.17M token windows (~1.4 GB)
  out/weak_labels/                                         rule-based labels
  out/human_labels/human_labels.csv                        human labels, linked to windows by labels.py. In Colab, a
                                                           human_labels.csv already in Drive > labels wins over this one
  sp493/universe.csv, sp493/validation/sample_key.csv, sample_v2_key.csv, ai_talk_key.csv   sectors and sampling weights
Not included: sentences.csv.gz (training does not need the raw text) and anything else in the repo.

--v2 writes a second, small bundle for the v2 model (colab_train_v2.ipynb), to put next to the big one on Drive:
  sp493/model/*.py                                         the code as it is now
  out/v2/weak_labels/                                      v2's rule labels (run 1's four, and time)
  out/v2/human_labels/                                     v2's human labels, their summary and the tone frame
  out/checkpoints/encoder_pretrained.pt                    run 1's pretrained encoder, which v2 starts from (leave it
                                                           out with --no-encoder: Colab then takes the copy run 1
                                                           left in Drive > model_training > checkpoints)
  out/v2/bundle_info.json                                  fingerprints of the windows and the encoder these labels
                                                           belong to. The notebook stops if Drive's do not match, since
                                                           labels attached to the wrong windows would train nonsense.
  sp493/validation/tone_key.csv

The token windows are the transcripts in another form, so keep the folder private to the team: never make it
public, and don't commit the bundle.
Writes  sp493/model/out/colab_bundle.tar.gz, or with --v2 colab_v2.tar.gz (local only)
Usage:  python sp493/model/pack_for_colab.py [--no-windows]   (--no-windows: code + labels only, a few MB, for
        sending new code to a Colab session that already has the windows)
        python sp493/model/pack_for_colab.py --v2 [--no-encoder]   (after v2_labels.py and SP493_MODEL=v2 weak_labels.py)
"""
import argparse
import hashlib
import io
import json
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import MODEL_DIR, MODELS, OUT, PRETRAINED, ROOT, WINDOWS  # noqa: E402

ENCODER = "encoder_pretrained.pt"
DOWNLOADED = ROOT / "training_data_12.12" / "model_training" / "checkpoints"      # run 1's Drive folder, if downloaded


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def pack_v2(with_encoder):
    v2 = OUT / "v2"
    files = sorted(MODEL_DIR.glob("*.py")) + [ROOT / "sp493/validation/tone_key.csv"]
    files += [v2 / "weak_labels" / f"{h}.npy" for h in MODELS["v2"]["heads"]] + [v2 / "weak_labels" / "summary.json"]
    files += [v2 / "human_labels" / n for n in ("human_labels.csv", "labels_info.json")]
    missing = [str(p.relative_to(ROOT)) for p in files + [WINDOWS / "ids.u16", WINDOWS / "info.json"] if not p.exists()]
    if missing:
        sys.exit("missing (run v2_labels.py and SP493_MODEL=v2 weak_labels.py first): " + ", ".join(missing))
    frame = v2 / "human_labels" / "tone_frame.npy"
    files += [frame] if frame.exists() else []
    encoder = next((p for p in (PRETRAINED / ENCODER, DOWNLOADED / ENCODER) if p.exists()), None)
    if encoder is None:
        sys.exit(f"{ENCODER} is not on this machine (looked in out/checkpoints/ and {DOWNLOADED.relative_to(ROOT)}/): "
                 "download it from Drive > model_training > checkpoints, so the bundle can say which encoder v2 needs")
    info = {"built": time.strftime("%Y-%m-%d %H:%M:%S"), "windows": json.loads((WINDOWS / "info.json").read_text()),
            "ids_sha256": sha256(WINDOWS / "ids.u16"), "encoder_sha256": sha256(encoder),
            "labels_per_head": json.loads((v2 / "human_labels" / "labels_info.json").read_text())["labels_per_head"],
            "weak_labels": json.loads((v2 / "weak_labels" / "summary.json").read_text())}
    named = [(p, p.relative_to(ROOT).as_posix()) for p in files]
    if with_encoder:
        named.append((encoder, (PRETRAINED / ENCODER).relative_to(ROOT).as_posix()))
    out = OUT / "colab_v2.tar.gz"
    with tarfile.open(out, "w:gz", compresslevel=1) as tar:
        for p, name in named:
            tar.add(p, arcname=name)
        data = json.dumps(info, indent=1).encode()
        member = tarfile.TarInfo((v2 / "bundle_info.json").relative_to(ROOT).as_posix())
        member.size, member.mtime = len(data), time.time()
        tar.addfile(member, io.BytesIO(data))
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size / 1e6:.0f} MB, {len(named) + 1} files"
          + ("" if with_encoder else f", without {ENCODER}") + f"). Human labels per head: {info['labels_per_head']}.\n"
          "Upload it to Google Drive > Georgetown Research > model_training, next to colab_bundle.tar.gz, then open "
          "colab_train_v2.ipynb in Colab and Run all.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-windows", action="store_true")
    ap.add_argument("--v2", action="store_true", help="the small bundle for the v2 model")
    ap.add_argument("--no-encoder", action="store_true", help="with --v2: leave the pretrained encoder out (82 MB)")
    a = ap.parse_args()
    if a.v2:
        return pack_v2(not a.no_encoder)
    files = sorted(MODEL_DIR.glob("*.py")) + [OUT / "tokenizer.json", ROOT / "sp493/universe.csv",
                                              ROOT / "sp493/validation/sample_key.csv",
                                              ROOT / "sp493/validation/sample_v2_key.csv",
                                              ROOT / "sp493/validation/ai_talk_key.csv"]
    if not a.no_windows:
        files += [WINDOWS / n for n in ("ids.u16", "meta.csv.gz", "info.json", "section.npy")]
        files += sorted((OUT / "weak_labels").glob("*"))
    files.append(OUT / "human_labels" / "human_labels.csv")
    missing = [str(p.relative_to(ROOT)) for p in files if not p.exists()]
    if missing:
        sys.exit("missing (run windows.py, weak_labels.py and labels.py first): " + ", ".join(missing))
    out = OUT / ("colab_code_and_labels.tar" if a.no_windows else "colab_bundle.tar.gz")
    with tarfile.open(out, "w" if a.no_windows else "w:gz", **({} if a.no_windows else {"compresslevel": 1})) as tar:
        for p in files:
            tar.add(p, arcname=str(p.relative_to(ROOT)))
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size / 1e9:.2f} GB, {len(files)} files). "
          "Upload it to Google Drive > Georgetown Research > model_training, then open colab_train.ipynb in Colab.")


if __name__ == "__main__":
    main()
