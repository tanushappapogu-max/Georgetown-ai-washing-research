"""Shared paths, the data contract and privacy guards for the classifier robustness check.

Every script in sp493/classifier imports this module. Two output locations:
  private/   git-ignored. Labels, sentence text, embeddings, models and unit-level predictions.
  results/   committed. Aggregate, non-text tables and figures only, written through write_public_csv().
The data contract (column by column) is in SCHEMA.md.
"""
from __future__ import annotations

import csv
import datetime as _dt
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIVATE = HERE / "private"
RESULTS = HERE / "results"
SUMMARY_CSV = HERE / "classifier_vs_keyword_summary.csv"

VALIDATION = ROOT / "sp493" / "validation"
SAMPLE_KEY = VALIDATION / "sample_key.csv"
SAMPLE = VALIDATION / "sample.csv"
UNIVERSE = ROOT / "sp493" / "universe.csv"
SENTENCES = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"
KEYWORD_PRE_POST = ROOT / "sp493" / "analysis_full" / "summary_pre_post.csv"

LABELS = PRIVATE / "labels.csv"
LABELS_MANIFEST = PRIVATE / "labels_manifest.json"
CACHE = PRIVATE / "embedding_cache"
MODEL_DIR = PRIVATE / "model"
STATUS_FILE = RESULTS / "validation_status.json"

DEFAULT_ENCODER = "sentence-transformers/all-mpnet-base-v2"
TEST_ENCODER = "test:hashing"          # deterministic, offline, for unit tests only; never reportable
SEED = 20261109
CHATGPT = "2022-11-30"
MIN_WORDS = 6                          # same rule as build_sample.py: unflagged units shorter than this are not sampled
POSITIVE_TIERS = {"core", "weak"}      # keyword filter says "about AI"
FILTER_TIERS = ("core", "weak", "borderline", "none")
INSUFFICIENT = "insufficient labeled observations"
STATUS_LABEL = "robustness check; pending/conditional on adjudicated human validation"

# Columns that hold (or may hold) transcript text or free-text notes. They may appear only in private/ files.
TEXT_FIELDS = {"text", "previous_unit", "next_unit", "context", "sentence", "coder1_notes", "coder2_notes",
               "notes", "adjudication_notes", "exclusion_reason"}
# Columns that identify individual sampled units. Kept out of committed tables too.
UNIT_ID_FIELDS = {"unit_id", "source_unit_id"}
LABEL_FIELDS = {"coder1_about_ai", "coder2_about_ai", "adjudicated_about_ai", "gold_about_ai"}

YES, NO, UNCLEAR = "1", "0", "unclear"
csv.field_size_limit(10 ** 8)


class PipelineStop(Exception):
    """A deliberate, explained refusal to continue (missing labels, unvalidated model, ...)."""


def stop(msg: str):
    raise PipelineStop(msg)


def run_cli(fn):
    """Run a CLI main(); turn PipelineStop into a clear message and exit code 2."""
    try:
        fn()
    except PipelineStop as e:
        print(f"\nSTOPPED: {e}", file=sys.stderr)
        sys.exit(2)


def norm_label(v):
    """Coder/adjudicator value -> '1', '0', 'unclear', or None (blank). Anything else raises ValueError."""
    s = (v or "").strip().lower()
    if s == "":
        return None
    if s in ("1", "1.0", "yes", "y", "true", "ai"):
        return YES
    if s in ("0", "0.0", "no", "n", "false"):
        return NO
    if s in ("unclear", "?", "u"):
        return UNCLEAR
    raise ValueError(s)


def truthy(v) -> bool:
    return (v or "").strip().lower() in ("1", "yes", "y", "true", "x")


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now_utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_private_csv(path, rows, fields):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


MAX_PUBLIC_STRING = 240


def check_public(fields, rows):
    """Refuse to write a committed table that has text, unit ids or labels, or any long free-text value."""
    bad = set(fields) & (TEXT_FIELDS | UNIT_ID_FIELDS | LABEL_FIELDS)
    if bad:
        stop(f"refusing to write a public table with private columns {sorted(bad)}")
    for r in rows:
        for k in fields:
            v = r.get(k)
            if isinstance(v, str) and len(v) > MAX_PUBLIC_STRING:
                stop(f"refusing to write a public table: column '{k}' holds a {len(v)}-character string "
                     f"(possible text leak)")


def write_public_csv(path, rows, fields):
    check_public(fields, rows)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: fmt(r.get(k)) for k in fields})


def fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}" if v == v else "nan"
    return "" if v is None else v


def load_sectors(path=UNIVERSE):
    """ticker -> GICS sector, read-only from universe.csv; {} if the file is absent."""
    if not Path(path).exists():
        return {}
    return {r["ticker"]: r.get("gics_sector", "") for r in read_rows(path)}


# --------------------------------------------------------------------------------------------------------------
# Model-input label file contract (written by prepare_labels.py, read by train_evaluate.py)
# --------------------------------------------------------------------------------------------------------------
LABEL_COLUMNS = ["unit_id", "source_unit_id", "ticker", "sector", "calendar_year", "calendar_quarter", "period",
                 "source_tier", "filter_tier", "matched_terms", "weight", "gold_about_ai", "gold_source",
                 "previous_unit", "text", "next_unit"]


def load_training_labels(labels_path=LABELS, manifest_path=LABELS_MANIFEST, verbose=True):
    """Load the model-input label file, refusing anything that is absent, incomplete, unresolved or unclear.

    Returns (pandas.DataFrame, manifest dict). Prints the label accounting before returning.
    """
    import pandas as pd

    labels_path, manifest_path = Path(labels_path), Path(manifest_path)
    if not labels_path.exists() or not manifest_path.exists():
        stop("no adjudicated human labels found "
             f"({labels_path.name} / {manifest_path.name} missing in {labels_path.parent}).\n"
             "  The classifier is trained only on the finished, adjudicated coding sample. Run prepare_labels.py "
             "with both coders' files and the adjudication file first (see sp493/classifier/README.md).")
    man = read_json(manifest_path)
    c = man.get("counts", {})
    if verbose:
        print("Label accounting (from prepare_labels.py):")
        for k in ("sample_units", "labels_available", "excluded", "unresolved", "missing", "unclear_not_excluded",
                  "eligible", "eligible_positive", "eligible_negative"):
            print(f"  {k:22s} {c.get(k, 'n/a')}")
    if man.get("status") != "complete":
        stop(f"label manifest status is '{man.get('status')}', not 'complete': labels are incomplete or unresolved")
    for k in ("unresolved", "missing", "unclear_not_excluded"):
        if c.get(k, 0):
            stop(f"{c[k]} labels are {k.replace('_', ' ')}; resolve or explicitly exclude them first")
    if sha256_file(labels_path) != man.get("labels_sha256"):
        stop("labels.csv does not match its manifest (edited after prepare_labels.py?); rerun prepare_labels.py")
    df = pd.read_csv(labels_path, dtype=str, keep_default_na=False)
    missing_cols = [col for col in LABEL_COLUMNS if col not in df.columns]
    if missing_cols:
        stop(f"labels.csv is missing columns {missing_cols}")
    if df["unit_id"].duplicated().any():
        stop("labels.csv has duplicate unit_id values")
    bad = ~df["gold_about_ai"].isin(["0", "1"])
    if bad.any():
        stop(f"{int(bad.sum())} rows of labels.csv have a gold label other than 0/1 (unclear or blank)")
    if len(df) != c.get("eligible"):
        stop("labels.csv row count differs from the manifest's eligible count")
    df["y"] = df["gold_about_ai"].astype(int)
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce").fillna(1.0)
    return df, man
