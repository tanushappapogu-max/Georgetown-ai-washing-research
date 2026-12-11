"""Stage 1 labels: rough labels from rules ("weak supervision"), so the heads can start learning before human labels.

Each labeling function looks at one sentence and either votes for a category or abstains. A head's weak label is the
majority vote; a tie or no votes means "no label" (-1), and that sentence is not used for that head. The human-coded
samples later correct whatever these rules get wrong, so they only need to be roughly right and to abstain when unsure.

about_ai      yes: the frozen filter found a core AI term. no: the filter found nothing, or only automation /
              infrastructure terms, or a known false alarm: "NIM" at a bank (net interest margin, not NVIDIA's NIM;
              a bare "NIM" with no sign either way is left unlabeled), "model" in a business sense, "agent" meaning a
              person. Other weak-only hits are left unlabeled.
              Then the neighbors (use_neighbors), because the coding guide lets them decide what "it" or "this" means:
              a "no" right next to a "yes" becomes unlabeled, and a sentence whose only hit is an everyday word
              (model, agent, inference, tokens) with no AI next to it becomes "no".
              These rules come from the coding guide, not from the human labels the model is later tested on.
tone          (AI sentences only) positive / negative cue words; a sentence with neither is neutral; a tie abstains.
specificity   (AI sentences only) a number with a unit -> quantified; a named product, customer, deployment or
              use case -> concrete; generic talk ("AI opportunity", "leverage AI") -> vague.
actuality     (AI sentences only) deployed / launched / in use -> realized; will / plan to / building -> planned;
              could / may / potential / believe -> hypothetical.

Reads   sp493/analysis_full/sentences.csv.gz (same order and filtering as windows.py)
Writes  out/weak_labels/<head>.npy   int8 per window: category index (config.HEADS order) or -1     local only
        out/weak_labels/summary.json how many windows each head labels, by category
Usage: python sp493/model/weak_labels.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows as W  # noqa: E402
from config import HEADS, OUT, SENTENCES  # noqa: E402

OUTDIR = OUT / "weak_labels"
R = lambda p: re.compile(p, re.I)  # noqa: E731

OTHER_AI = R(r"\bA\.?I\b|artificial intelligence|machine learning|generative|LLMs?\b|language model|neural|chatgpt|openai")
NIM = re.compile(r"\bNIMs?\b")
BANK_NIM = R(r"net interest|margin|deposit|loan|rate|yield|bank|basis points|bps")
MODEL_BUSINESS = R(r"\b(business|operating|financial|pricing|revenue|credit|risk|valuation|delivery|service|"
                   r"subscription|franchise|asset[- ]light|hybrid|economic|go[- ]to[- ]market|capital|staffing|"
                   r"care|payment|distribution|retail|wholesale|margin|earnings|forecast(ing)?|year|car|vehicle)\s+models?\b"
                   r"|\bmodel (year|lineup|s\b)|\bmodels? (year|lineup)")
AGENT_PERSON = R(r"\b(insurance|real estate|independent|transfer|paying|travel|leasing|customer service|call center|"
                 r"booking|exclusive|captive|registered|sales)\s+agents?\b|\bagents? (and brokers|network|force|commission)")

POS = R(r"\b(opportunit\w*|excit\w*|strong\w*|growth|grow\w*|benefit\w*|accelerat\w*|transform\w*|lead\w*|momentum|"
        r"exceptional|proud|confident|record|unlock\w*|enhanc\w*|improv\w*|efficien\w*|productiv\w*|win\w*|"
        r"great|tremendous|powerful|differentiat\w*|tailwind\w*|demand|success\w*|innovat\w*)\b")
NEG = R(r"\b(risks?(?! manage)|risky|concern\w*|challeng\w*|uncertain\w*|headwind\w*|cautious\w*|threat\w*|disappoint\w*|"
        r"slow\w*|declin\w*|lawsuit\w*|delay\w*|pressure\w*|disrupt\w*|weak\w*|loss\w*|costly|"
        r"expensive|hype|bubble|skeptic\w*|careful|not yet|haven't seen|no meaningful)\b")
QUANT = R(r"\d[\d,.]*\s*(%|percent|basis points|bps|x\b|times|million|billion|thousand|hours|days|customers|"
          r"users|agents|models|use cases|deployments|employees|engineers|points|gigawatts?|megawatts?)|\$\s?\d")
CONCRETE = R(r"\b(deploy\w*|launch\w*|rolled out|roll\w* out|implement\w*|pilot\w*|use cases?|customers? (are|is) "
             r"using|copilot|agentforce|chatbot|assistant|platform|tool|application|product|feature|workflow|"
             r"underwriting|fraud|claims|call center|coding|developers|data center|gpus?|nvidia|microsoft|google|"
             r"openai|aws|azure|partnership|contract|signed)\b")
VAGUE = R(r"\b(ai journey|leverage ai|harness\w*|opportunit\w*|potential|exciting|transformational|"
          r"(the )?power of ai|ai[- ]driven|ai[- ]powered|embrace|explore\w*|exploring|early innings|"
          r"long[- ]term|over time|the future|broadly|across the (business|enterprise|company))\b")
REALIZED = R(r"\b(deployed|launched|rolled out|implemented|introduced|delivered|generated|saved|reduced|"
             r"is now (live|available)|went live|we (have|'ve) (built|deployed|launched|seen|added)|are (using|seeing|"
             r"deploying)|already|last quarter|this quarter|in the quarter|during the quarter|achieved|completed)\b")
PLANNED = R(r"\b(will (launch|deploy|roll|introduce|invest|expand|begin|start|add|bring|release)|plan(ning|s)? to|"
            r"expect to (launch|deploy|roll|introduce)|next (quarter|year)|later this year|"
            r"are building|in the process of|on track to|intend\w* to|preparing to|we'll be (launching|rolling))\b")
HYPO = R(r"\b(could|may|might|would|potential\w*|possib\w*|believe|hope|opportunit\w*|over time|long[- ]term|"
         r"eventually|someday|if\b|imagine|envision|we think|we see a (big|huge|significant)|has the ability)\b")


def about_ai_votes(r, text):
    kind, unc, terms = r["kind"], r["uncertain"], [t for t in r["terms"].split(";") if t]
    v = []
    if kind == "ai" and unc == "0":
        nim_only = (all(t in ("named AI product", "named AI product (any case)") for t in terms)
                    and NIM.search(text) and not OTHER_AI.search(text))
        if not nim_only:
            v.append(1)
        elif BANK_NIM.search(text):
            v.append(0)
    elif kind in ("out", "auto", "infra"):
        v.append(0)
    elif kind == "ai" and unc == "1":                         # weak-only: vote "no" only on a known false alarm
        if "model (bare)" in terms and MODEL_BUSINESS.search(text):
            v.append(0)
        if "agent" in terms and AGENT_PERSON.search(text):
            v.append(0)
    return v


def content_votes(text):
    tone = []
    p, n = len(POS.findall(text)), len(NEG.findall(text))
    if p > n:
        tone.append("positive")
    elif n > p:
        tone.append("negative")
    elif p == 0:
        tone.append("neutral")
    spec = []
    if QUANT.search(text):
        spec.append("quantified")
    elif CONCRETE.search(text):
        spec.append("concrete")
    elif VAGUE.search(text) or len(text.split()) < 25:
        spec.append("vague")
    act = []
    if REALIZED.search(text):
        act.append("realized")
    if PLANNED.search(text):
        act.append("planned")
    if HYPO.search(text) and not act:
        act.append("hypothetical")
    return {"tone": tone, "specificity": spec, "actuality": act}


def vote(votes, cats):
    """Majority vote -> category index, or -1 for no votes or a tie."""
    if not votes:
        return -1
    c = Counter(votes).most_common()
    if len(c) > 1 and c[0][1] == c[1][1]:
        return -1
    return cats.index(str(c[0][0]))


def label_row(r, text):
    out = {"about_ai": vote([str(x) for x in about_ai_votes(r, text)], HEADS["about_ai"])}
    is_ai = out["about_ai"] == HEADS["about_ai"].index("1")
    cv = content_votes(text) if is_ai else {}
    for h in ("tone", "specificity", "actuality"):
        out[h] = vote(cv.get(h, []), HEADS[h]) if is_ai else -1
    return out


EVERYDAY = {"model (bare)", "agent", "inference", "tokens"}         # filter terms that are usually not about AI


def use_neighbors(rows, about):
    """about_ai labels of one call's sentences, in order, adjusted for the sentences next to them."""
    yes = [a == 1 for a in about]
    out = list(about)
    for i, r in enumerate(rows):
        ai_next_door = any(yes[max(0, i - 1):i]) or any(yes[i + 1:i + 2])
        if about[i] == 0 and ai_next_door:
            out[i] = -1
        elif about[i] == -1 and r["uncertain"] == "1" and not ai_next_door:
            if {t for t in r["terms"].split(";") if t} <= EVERYDAY:
                out[i] = 0
    return out


def main():
    info = W.load()[1]
    if info["sentences_sha256"] != W.file_sha256(SENTENCES):
        sys.exit("sentences.csv.gz changed since windows.py ran: rebuild the windows first")
    n = info["windows"]
    arrays = {h: np.full(n, -1, dtype=np.int8) for h in HEADS}
    i = 0
    for _, rows in W.calls(SENTENCES):
        kept = [(r, W.clean(r["text"])) for r in rows]
        kept = [(r, t) for r, t in kept if W.keep(t)]
        labels = [label_row(r, t) for r, t in kept]
        about = use_neighbors([r for r, _ in kept], [lab["about_ai"] for lab in labels])
        for lab, a in zip(labels, about):
            for h, v in lab.items():
                arrays[h][i] = v
            arrays["about_ai"][i] = a
            i += 1
    assert i == n, f"row count {i} does not match the windows ({n})"
    OUTDIR.mkdir(parents=True, exist_ok=True)
    summary = {}
    for h, arr in arrays.items():
        np.save(OUTDIR / f"{h}.npy", arr)
        cnt = Counter(arr.tolist())
        summary[h] = {"labeled": int(n - cnt.get(-1, 0)),
                      **{cat: int(cnt.get(k, 0)) for k, cat in enumerate(HEADS[h])}}
    (OUTDIR / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
