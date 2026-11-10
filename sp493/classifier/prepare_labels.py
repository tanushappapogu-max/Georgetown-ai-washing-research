"""Turn the finished human coding into the private model-input label file.

Reads
  coder files       one or more copies of sp493/validation/sample.csv with coder1_about_ai and/or coder2_about_ai
                    filled (e.g. sample_labels_JS.csv, sample_labels_XY.csv). Values are merged by unit_id only.
  adjudication file a "safe" file without sentence text: unit_id, adjudicated_about_ai, and optionally
                    exclude (1 = drop this unit from training) and exclusion_reason. See SCHEMA.md.
  sample key        sp493/validation/sample_key.csv (hidden strata, filter tier, sampling weights; read-only)
  sample text       sp493/validation/sample.csv (local only) if present; otherwise the coder files' text columns
  universe.csv      GICS sector per ticker (read-only)
Writes
  private/labels.csv            model input: gold label + strata + the sentence and its two neighbours (git-ignored)
  private/labels_manifest.json  counts, rules applied, input and output hashes (git-ignored)
  results/label_audit_summary.csv  disagreement audit: counts only, no text, no unit ids (safe to commit)

Gold label rule
  - adjudicated_about_ai is the gold label (1 or 0).
  - A unit with exclude = 1 in the adjudication file is excluded (counted, never trained on).
  - adjudicated 'unclear' blocks training unless that unit is explicitly excluded or --exclude-unclear is given.
  - No adjudication: by default the unit is "missing" and blocks training. With --accept-coder-agreement, a unit
    that BOTH coders labeled identically (1/1 or 0/0) takes that label. One coder's answer alone is never used,
    and a coder disagreement without an adjudication is "unresolved" and blocks training.
If anything blocks, labels.csv is not written and the script exits with code 2 after printing the counts.

Usage
  python sp493/classifier/prepare_labels.py --coder-files A.csv B.csv --adjudication ADJ.csv
         [--accept-coder-agreement] [--exclude-unclear]
"""
from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clf_common as cc  # noqa: E402

CODER_COLS = ("coder1_about_ai", "coder2_about_ai")
UNSAFE_ADJ_COLS = {"text", "previous_unit", "next_unit", "context", "sentence"}


def merge_coder_files(paths):
    """unit_id -> {coder col: label}, and unit_id -> (previous, text, next) when the files carry text."""
    labels, texts = collections.defaultdict(dict), {}
    for p in paths:
        rows = cc.read_rows(p)
        if rows and "unit_id" not in rows[0]:
            cc.stop(f"{Path(p).name}: no unit_id column")
        for r in rows:
            uid = r["unit_id"].strip()
            if (r.get("adjudicated_about_ai") or "").strip():
                cc.stop(f"{Path(p).name}: has adjudicated_about_ai values. Put adjudications only in the "
                        "adjudication file so there is one source of truth")
            for col in CODER_COLS:
                try:
                    v = cc.norm_label(r.get(col))
                except ValueError:
                    cc.stop(f"{Path(p).name}: unit {uid} has an invalid {col} value (allowed: 1, 0, unclear)")
                if v is None:
                    continue
                if col in labels[uid] and labels[uid][col] != v:
                    cc.stop(f"unit {uid}: {col} differs between coder files")
                labels[uid][col] = v
            if "text" in r:
                t = (r.get("previous_unit", ""), r.get("text", ""), r.get("next_unit", ""))
                if uid in texts and texts[uid] != t:
                    cc.stop(f"unit {uid}: sentence text differs between coder files; coder files must be "
                            "unedited copies of sample.csv")
                texts[uid] = t
    return labels, texts


def read_adjudication(path):
    rows = cc.read_rows(path)
    cols = set(rows[0]) if rows else set()
    if rows and not {"unit_id", "adjudicated_about_ai"} <= cols:
        cc.stop(f"{Path(path).name}: needs columns unit_id and adjudicated_about_ai")
    if cols & UNSAFE_ADJ_COLS:
        cc.stop(f"{Path(path).name}: the adjudication file must not hold sentence text "
                f"(found {sorted(cols & UNSAFE_ADJ_COLS)}); keep only unit_id, adjudicated_about_ai, exclude, "
                "exclusion_reason")
    out = {}
    for r in rows:
        uid = r["unit_id"].strip()
        if uid in out:
            cc.stop(f"{Path(path).name}: unit {uid} appears twice")
        try:
            v = cc.norm_label(r.get("adjudicated_about_ai"))
        except ValueError:
            cc.stop(f"{Path(path).name}: unit {uid} has an invalid adjudicated_about_ai value")
        out[uid] = {"label": v, "exclude": cc.truthy(r.get("exclude"))}
    return out


def decide(c1, c2, adj, accept_agreement, exclude_unclear):
    """-> (status, gold, gold_source). status in eligible/excluded/unresolved/missing/unclear_not_excluded."""
    if adj and adj["exclude"]:
        return "excluded", None, "explicit exclusion"
    a = adj["label"] if adj else None
    if a in (cc.YES, cc.NO):
        return "eligible", a, "adjudicated"
    if a == cc.UNCLEAR:
        return ("excluded", None, "adjudicated unclear (--exclude-unclear)") if exclude_unclear \
            else ("unclear_not_excluded", None, "")
    if c1 is not None and c2 is not None and c1 != c2:
        return "unresolved", None, ""
    if accept_agreement and c1 is not None and c1 == c2:
        if c1 == cc.UNCLEAR:
            return ("excluded", None, "both coders unclear (--exclude-unclear)") if exclude_unclear \
                else ("unclear_not_excluded", None, "")
        return "eligible", c1, "coder agreement (--accept-coder-agreement)"
    return "missing", None, ""


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else None


def build(key_rows, coder_labels, adjudication, texts, sectors, accept_agreement, exclude_unclear):
    key_ids = {r["unit_id"] for r in key_rows}
    unknown = (set(coder_labels) | set(adjudication)) - key_ids
    if unknown:
        cc.stop(f"{len(unknown)} unit ids in the coder/adjudication files are not in sample_key.csv "
                "(join is by unit_id only; check you are using the matching sample)")
    status_n = collections.Counter()
    out, audit = [], collections.Counter()
    strata_both, strata_dis = collections.Counter(), collections.Counter()
    pairs = []
    for k in key_rows:
        uid = k["unit_id"]
        lab = coder_labels.get(uid, {})
        c1, c2 = lab.get("coder1_about_ai"), lab.get("coder2_about_ai")
        adj = adjudication.get(uid)
        audit["coder1_labeled"] += c1 is not None
        audit["coder2_labeled"] += c2 is not None
        audit["adjudicated_value_present"] += bool(adj and adj["label"] is not None)
        if c1 is not None and c2 is not None:
            pairs.append((c1, c2))
            audit[f"pattern coder1={c1} coder2={c2}"] += 1
            for dim in ("period", "source_tier", "filter_tier"):
                strata_both[(dim, k[dim])] += 1
                strata_dis[(dim, k[dim])] += c1 != c2
            if c1 != c2 and adj and adj["label"] is not None:
                side = ("coder1" if adj["label"] == c1 else "coder2" if adj["label"] == c2 else "neither")
                audit[f"disagreement settled toward {side}"] += 1
        status, gold, src = decide(c1, c2, adj, accept_agreement, exclude_unclear)
        status_n[status] += 1
        if status != "eligible":
            continue
        audit[f"gold source: {src}"] += 1
        prev, text, nxt = texts.get(uid, ("", "", ""))
        out.append({"unit_id": uid, "source_unit_id": k.get("source_unit_id", ""), "ticker": k["ticker"],
                    "sector": sectors.get(k["ticker"], ""), "calendar_year": k.get("calendar_year", ""),
                    "calendar_quarter": k.get("calendar_quarter", ""), "period": k["period"],
                    "source_tier": k["source_tier"], "filter_tier": k["filter_tier"],
                    "matched_terms": k.get("matched_terms", ""), "weight": k.get("weight", "1"),
                    "gold_about_ai": gold, "gold_source": src,
                    "previous_unit": prev, "text": text, "next_unit": nxt})
    counts = {"sample_units": len(key_rows),
              "labels_available": sum(1 for k in key_rows if coder_labels.get(k["unit_id"]) or
                                      (adjudication.get(k["unit_id"]) or {}).get("label") is not None),
              "excluded": status_n["excluded"], "unresolved": status_n["unresolved"],
              "missing": status_n["missing"], "unclear_not_excluded": status_n["unclear_not_excluded"],
              "eligible": status_n["eligible"],
              "eligible_positive": sum(r["gold_about_ai"] == cc.YES for r in out),
              "eligible_negative": sum(r["gold_about_ai"] == cc.NO for r in out),
              "double_coded": len(pairs), "coder_disagreements": sum(a != b for a, b in pairs)}
    binary = [(a, b) for a, b in pairs if cc.UNCLEAR not in (a, b)]
    audit_rows = [{"section": "counts", "group": "all", "metric": k, "value": v} for k, v in counts.items()]
    audit_rows += [{"section": "coding", "group": "all", "metric": k, "value": v} for k, v in sorted(audit.items())]
    audit_rows += [{"section": "agreement", "group": "all", "metric": "percent_agreement",
                    "value": (sum(a == b for a, b in pairs) / len(pairs)) if pairs else cc.INSUFFICIENT},
                   {"section": "agreement", "group": "all", "metric": "kappa_3cat",
                    "value": kappa(pairs) if pairs else cc.INSUFFICIENT},
                   {"section": "agreement", "group": "all", "metric": "kappa_binary",
                    "value": kappa(binary) if binary else cc.INSUFFICIENT}]
    for (dim, val), n in sorted(strata_both.items()):
        audit_rows.append({"section": "disagreement_by_stratum", "group": f"{dim}={val}",
                           "metric": "double_coded", "value": n})
        audit_rows.append({"section": "disagreement_by_stratum", "group": f"{dim}={val}",
                           "metric": "disagreements", "value": strata_dis[(dim, val)]})
    return out, counts, audit_rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--coder-files", nargs="+", required=True)
    ap.add_argument("--adjudication", required=True)
    ap.add_argument("--key", default=str(cc.SAMPLE_KEY))
    ap.add_argument("--sample", default=str(cc.SAMPLE), help="sample.csv with the sentence text (local only)")
    ap.add_argument("--universe", default=str(cc.UNIVERSE))
    ap.add_argument("--accept-coder-agreement", action="store_true",
                    help="use the shared label when both coders agree and no adjudication is recorded")
    ap.add_argument("--exclude-unclear", action="store_true",
                    help="explicitly exclude every unit whose final label is 'unclear'")
    ap.add_argument("--out", default=str(cc.LABELS))
    ap.add_argument("--manifest", default=str(cc.LABELS_MANIFEST))
    ap.add_argument("--audit-out", default=str(cc.RESULTS / "label_audit_summary.csv"))
    args = ap.parse_args(argv)

    for p in args.coder_files + [args.adjudication, args.key]:
        if not Path(p).exists():
            cc.stop(f"input file not found: {p}")
    key_rows = cc.read_rows(args.key)
    coder_labels, texts = merge_coder_files(args.coder_files)
    if Path(args.sample).exists():
        _, sample_texts = merge_coder_files([args.sample])
        texts = {**texts, **sample_texts}
    adjudication = read_adjudication(args.adjudication)
    out, counts, audit_rows = build(key_rows, coder_labels, adjudication, texts, cc.load_sectors(args.universe),
                                    args.accept_coder_agreement, args.exclude_unclear)
    cc.write_public_csv(args.audit_out, audit_rows, ["section", "group", "metric", "value"])

    print("Label accounting:")
    for k, v in counts.items():
        print(f"  {k:22s} {v}")
    blockers = {k: counts[k] for k in ("unresolved", "missing", "unclear_not_excluded") if counts[k]}
    no_text = sum(1 for r in out if not r["text"].strip())
    rules = {"accept_coder_agreement": args.accept_coder_agreement, "exclude_unclear": args.exclude_unclear}
    manifest = {"status": "incomplete", "counts": counts, "rules": rules, "created_utc": cc.now_utc(),
                "inputs": {Path(p).name: cc.sha256_file(p) for p in args.coder_files + [args.adjudication, args.key]}}
    if blockers or no_text or counts["eligible"] == 0:
        cc.write_json(args.manifest, manifest)
        reasons = [f"{v} {k.replace('_', ' ')}" for k, v in blockers.items()]
        if no_text:
            reasons.append(f"{no_text} eligible units have no sentence text (sample.csv not found?)")
        if counts["eligible"] == 0:
            reasons.append("no eligible labels")
        hint = "" if args.accept_coder_agreement else (
            " If adjudicators filled only the disagreements, rerun with --accept-coder-agreement.")
        cc.stop("labels are not ready for training: " + "; ".join(reasons) + ". labels.csv was not written." + hint)
    cc.write_private_csv(args.out, out, cc.LABEL_COLUMNS)
    manifest.update(status="complete", labels_sha256=cc.sha256_file(args.out), labels_file=Path(args.out).name)
    cc.write_json(args.manifest, manifest)
    print(f"wrote {counts['eligible']} eligible labels to {args.out} (private, git-ignored)")
    print(f"wrote the audit summary (counts only) to {args.audit_out}")


if __name__ == "__main__":
    cc.run_cli(main)
