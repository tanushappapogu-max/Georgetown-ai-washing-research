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

The token windows are the transcripts in another form, so keep the folder private to the team: never make it
public, and don't commit the bundle.
Writes  sp493/model/out/colab_bundle.tar.gz (local only)
Usage:  python sp493/model/pack_for_colab.py [--no-windows]   (--no-windows: code + labels only, a few MB, for
        sending new code to a Colab session that already has the windows)
"""
import argparse
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import MODEL_DIR, OUT, ROOT, WINDOWS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-windows", action="store_true")
    a = ap.parse_args()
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
