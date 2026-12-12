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

v2 model (SP493_MODEL=v2; config.py): run 1's four arrays are reused as they are, and one head is new:
time          (every sentence) about the call itself (the operator's script, "we'll take our next question from",
              the forward-looking-statements disclaimer, the replay, "we look forward to speaking with you next
              quarter"): present.
              future: a future cue (will, expect, anticipate, plan to, is expected to, guidance raised, next year,
              going forward, on track to, margins should improve, ...) or a possibility (could transform, may unlock,
              has the potential to; a bare "could be" is not one). Phrases that look forward but are not are taken
              out first: what the speaker is about to say or will not say ("I'll now turn the call over", "the CFO
              will begin with an overview", "we won't give that number", "I was going to say"), idioms ("as you'd
              expect", "if you will") and expectations looked back on ("as expected", "than we anticipated", "ahead
              of our forecast", "we were going to").
              past: no future cue left, and a past result or event (grew, reported, launched, last quarter, year over
              year, we've seen), or an expectation looked back on.
              future again: neither, and a later date or the outlook itself ("by 2027", "our guidance assumes").
              present: none of these, and a present-tense statement or question (is, are, we see, we believe, can
              you, currently, today), speaker logistics, or 4 words or fewer ("Thank you."). Nothing at all: no label.
              The text comes from the token windows themselves (windows.target_texts), so the labels line up with the
              windows whatever copy of sentences.csv.gz this machine has.

Reads   run 1: sp493/analysis_full/sentences.csv.gz (same order and filtering as windows.py)
        v2:    out/windows/ and out/tokenizer.json; run 1's out/weak_labels/ (copied)
Writes  <weak labels folder>/<head>.npy  int8 per window: category index (config.HEADS order) or -1     local only
        <weak labels folder>/summary.json how many windows each head labels, by category
        (out/weak_labels/ for run 1, out/v2/weak_labels/ for v2)
Usage: python sp493/model/weak_labels.py                       (run 1)
       SP493_MODEL=v2 python sp493/model/weak_labels.py        (v2: ~20 minutes)
"""
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows as W  # noqa: E402
from config import HEADS, MODEL, OUT, SENTENCES, WEAK_LABELS  # noqa: E402

OUTDIR = WEAK_LABELS
RUN1_HEADS = ("about_ai", "tone", "specificity", "actuality")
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

# time (v2). A CALL_ONLY sentence is about the call itself. NOT_FORWARD and LOOKED_BACK phrases look forward but are
# not, and are taken out before FUTURE is looked for.
CALL_ONLY = R(r"\bforward[- ]looking (statements?|information|comments?|remarks?)\b|\bsafe harbor\b|"
              r"\bactual results (may|could|might|will)\b|\brisks and uncertainties\b|"
              r"\[operator instructions\]|\bfrom the line of\b|\blisten[- ]only\b|\bpress star\b|\b(webcast|replay)\b|"
              r"\bquestions? (will come|comes|is coming|will be coming|is|are coming) from\b|"
              r"\b(question[- ]and[- ]answer|q&a) (session|portion|period)\b|\bthis concludes\b|"
              r"\bplease (stand by|go ahead|proceed)\b|\byour line is (now )?open\b|\bis being recorded\b|"
              r"\breconciliations?\b|\bnon-GAAP (financial )?measures\b|\berrors, omissions,? or inaccuracies\b|"
              r"\b(call|conference|event) (may be|will be|is) recorded\b|\b(question|q&a) queue\b|"
              r"\b(placed|place you) in(to)? (the )?(question )?queue\b|\bremove yourself from (the )?(question )?queue\b|"
              r"\b(star|pound) (keys?|one|1|two|2|zero|0|then|followed)\b|\btouch[- ]?tone\b|"
              r"\bpick up (your|the) handset\b|\byour line (may be|is) (on mute|muted)\b|\bgo next\b|"
              r"\blook(ing)? forward to (speaking|talking|chatting|catching up|connecting|meeting|hearing from|"
              r"updating you|seeing (you|many|all|everyone|some)|your questions|answering|taking your|"
              r"our next (call|update))\b|"
              r"\b(we'll|we will|let's|we're going to|we are going to) (now )?(go|move|turn|take|have|do) (next |now |on )?"
              r"(to )?(the |our |one |a )?(next |last |final |first |more |one more |one last |another )*(\w+ )?"
              r"(questions?|caller|questioner)\b|"
              r"\b(we'll|we will|let's) (go|move|turn) (next |now |over )?to (?-i:[A-Z])[\w.'-]+"
              r"( (?-i:[A-Z])[\w.'-]+){0,3},? (with|at|from|of) (?-i:[A-Z])")
NOT_FORWARD = R(r"\bi('ll| will| won't| will not|'m going to| am going to|'m gonna|'m not going to| am not going to| plan to)\b|"
                r"\b(i|we) (was|were) (just |also |actually )?(going to|gonna) (say|ask|add|mention|point out|make|note|"
                r"touch|jump in|comment|suggest)\b|"
                r"\b(not going to|not gonna|won't|will not) (give|provide)( you| out)? (that|those|specific|specifics|any|"
                r"a specific|an exact|exact|guidance|numbers?|a number|more detail|details|quarterly)\b|"
                r"\b(not going to|not gonna|won't|will not) (get into|comment on|break (that|it|this|those) out|"
                r"quantify (that|it|this)|disclose|speculate|go into (that|the|more|specifics|details?))\b|"
                r"\bas you('ll| will) (see|hear|note)\b|\byou('ll| will) hear (more )?(from|about)\b|\bif you will\b|"
                r"\byou('ll| will) (see|hear|find)( \w+){0,3} (later today|later (on|in) (this|the|today's) call|"
                r"in a (moment|minute|second|bit)|shortly|momentarily)\b|"
                r"('ll| will| going to| gonna)( now| then| also| briefly| first| just)? (reference|refer (you )?to|"
                r"remind (you|everyone)|point out|note that|pause (here|there)|stop (here|there)|leave it (there|at that)|"
                r"jump in|(get|come back|return|circle back) to (that|this|it)( later| in a (moment|minute|second|bit)|"
                r" shortly| in (the )?q&a)|discuss|cover|talk (about|through|to)|"
                r"review|walk (you |us )?through|take (you |us )?through|go over|go through (the|our) (numbers|details|"
                r"results|financials|slides)|emphasize|mention|comment on|touch on|elaborate|highlight|speak (to|about)|"
                r"(begin|start|open|close|conclude|end|follow|finish) (with|by|off|up with|us off|the call|today's call)|"
                r"kick (us |it |things )?off|(turn|hand|pass) (the call|it|things) (over|back|off)|"
                r"open (up )?(the (call|line|lines|floor)|it up)|"
                r"take (your |our |the |some |a few |any )?(questions|next question|first question)|"
                r"(go|move|move on) to (questions|q&a|the (q&a|questions|phones|lines?))|"
                r"be (happy|glad|pleased) to (take|answer)|add (a few|some|a couple)|"
                r"share (some|a few|a couple of|his|her|their|our|my) (thoughts|comments|remarks|perspectives?|views)|"
                r"(provide|give)( you| us)?( an?| the| more| some| additional| further| a little| a bit of)?( more)? "
                r"(overview|update|summary|recap|color|detail|details|context|commentary)|"
                r"be (discussing|referring|referencing|covering|presenting|highlighting|speaking|joining (us|me)))\b|"
                r"\byou('ll| will) (find|see|note|hear) (\w+ ){0,3}(on|in|from) (slide|page|the (slide|presentation|appendix|"
                r"press|deck))|"
                r"\b(comments|remarks|discussion|presentation|call)( today| this morning| this afternoon)? will "
                r"(focus|cover|include|be|contain|reference)\b|\b(next|first|last|final) question\b|"
                r"\bas (you|one)('d| would| might| may| can| could| will)? (expect|imagine|anticipate|appreciate)\b|"
                r"\byou('ll| will) (remember|recall|notice|note)\b|"
                r"\bwill have (seen|noticed|heard|read)\b")
LOOKED_BACK = R(r"\b(as|than) (we |i |you |had |have |was |were |originally |previously |initially )*(expected|anticipated|"
                r"planned|forecasted|projected|guided|hoped|thought|feared)\b|\bthan forecast\b|"
                r"\b(we|i|they|management)( had| have|'ve|'d)? (expected|anticipated|planned|guided|forecasted|projected)\b|"
                r"\b(previously|originally|initially) (expected|anticipated|planned|guided|forecast(ed)?|projected)\b|"
                r"\b(was|were|had been) (expecting|anticipating|planning|forecasting|projecting|hoping)\b|"
                r"\b(was|were|wasn't|weren't) (just |also |actually |only |not |never )?(going to|gonna)\b|"
                r"\b(ahead of|above|below|behind|versus|against|relative to|compared (to|with)|in line with|exceed(ed|ing)|"
                r"beat|missed|short of) (our |the |its |their |prior |previous |internal |original |initial |own )*"
                r"(forecasts?|guidance|outlook)\b")
FUTURE = R(r"\b(will|won't|we'll|they'll|it'll|you'll|he'll|she'll|that'll|there'll|shall|going to|gonna|"
           r"expect(s|ing)?|anticipat(e|es|ing)|intend(s|ing)?|plan(s|ning)? to|aim(s|ing)? to|"
           r"(are|is|we're|they're|we|still|now|currently) targeting|forecast(s|ing)?|guid(e|ing) (to|for)|"
           r"(rais\w*|reaffirm\w*|reiterat\w*|maintain\w*|initiat\w*|introduc\w*|provid\w*|updat\w*|narrow\w*|issu\w*|"
           r"increas\w*|lower\w*)( our| the| its)?( [\w-]+){0,2} (guidance|outlook)|"
           r"(is|are|'s|'re|be) (now |still |currently |also )?(expected|anticipated|projected|forecast(ed)?|estimated|"
           r"scheduled|slated|likely|unlikely|set) to|(likely|unlikely) to|"
           r"(we|i|they|management|company) (also |now |still |currently )?projects?|projecting (to|that|for)|"
           r"going forward|looking ahead|look(ing)? forward to|in the (future|coming)|"
           r"(years|months|quarters) (ahead|to come)|next (year|quarter|fiscal|few|several|decade|generation)|"
           r"over the (next|coming)|(next|coming) \d+ (weeks|months|quarters|years)|"
           r"coming (year|quarter|weeks|months|years|quarters)|later (this|in the) (year|quarter|decade)|on track (to|for)|"
           r"poised to|(remainder|rest|balance) of (the|this) year|"
           r"should (see|continue|improve|help|benefit|drive|result|grow|increase|decline|decrease|remain|start|begin|"
           r"allow|enable|come|lead|expand|accelerate|moderate|normalize|be able)|how should we think about|"
           r"(could|may|might) (potentially |eventually |ultimately |also |even |well |one day )?(be able|become|transform|"
           r"drive|unlock|help|create|enable|lead|reshape|change|revolutionize|disrupt|accelerate|improve|reduce|"
           r"increase|add|bring|open|benefit|generate|allow|impact|affect|see|take|happen|come|result)|"
           r"(has|have|with) the (potential|ability|opportunity) to)\b")
LATER = R(r"\bby (the end of |year[- ]end |mid[- ])?20[2-4]\d\b|"                    # future unless the sentence is past
          r"\b(outlook|guidance) (for|assumes?|includes?|implies|calls for|reflects?|contemplates?|remains?|range)\b|"
          r"\b(full[- ]year|fiscal|20[2-4]\d) (outlook|guidance)\b")
PAST = R(r"\b(was|were|had|grew|increased|decreased|declined|rose|fell|delivered|reported|achieved|generated|completed|"
         r"ended|closed|posted|came|finished|saw|did|improved|expanded|returned|repurchased|paid|launched|introduced|"
         r"deployed|signed|added|acquired|announced|opened|hired|began|started|took|became|built|won|exceeded|"
         r"outperformed|saved|lowered|doubled|tripled|drove|gained|hosted|held|knew|raised|received|booked|"
         r"shipped|sold|bought|purchased|spent|entered|exited|benefited|contributed|resulted|represented|totaled|went|"
         r"made|gave|told)\b|"
         r"\b(have|has|'ve|had) (already |now |also |just |recently )?(seen|had|made|done|grown|built|launched|"
         r"delivered|achieved|added|deployed|introduced|completed|signed|started|begun|reduced)\b|"
         r"\b(last|prior|previous) (year|quarter|month|fiscal)\b|\b(ago|previously|historically|to date)\b|"
         r"\byear[- ]over[- ]year\b|\bsequentially\b|\bin the (first|second|third|fourth|last) quarter\b")
PRESENT = R(r"\b(today|currently|right now|at present|at this point|as of now|we're seeing|we are seeing|is|are|am|"
            r"isn't|aren't|remains?|continues? to|we see|we're|it's|that's|there's|we have|we've got|we believe|"
            r"we think|we know|we feel|can you|could you|how do you|what do you|how are you|do you|does|"
            r"have|has|do|don't|doesn't|can|can't|cannot|i think|i believe|i'm|you're|they're)\b")
FORWARD_WORDS = ("'ll", "will", "won't", "going to", "gonna", "plan to", "question", "expect", "imagine", "anticipate",
                 "appreciate")                                    # NOT_FORWARD cannot match without one of these


def time_votes(text):
    if CALL_ONLY.search(text):                                    # the operator's script, the legal disclaimer
        return ["present"]
    low = text.lower()
    said = NOT_FORWARD.sub(" ", text) if any(w in low for w in FORWARD_WORDS) else text
    rest = LOOKED_BACK.sub(" ", said)
    if FUTURE.search(rest):
        return ["future"]
    if PAST.search(rest) or LOOKED_BACK.search(said):
        return ["past"]
    if said == text and LATER.search(rest):                       # not when the speaker is only announcing a topic
        return ["future"]
    if rest != text or PRESENT.search(text) or len(text.split()) <= 4:   # speaker logistics; "Thank you."
        return ["present"]
    return []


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


def save(arrays, n):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    summary = {}
    for h, arr in arrays.items():
        np.save(OUTDIR / f"{h}.npy", arr)
        cnt = Counter(arr.tolist())
        summary[h] = {"labeled": int(n - cnt.get(-1, 0)),
                      **{cat: int(cnt.get(k, 0)) for k, cat in enumerate(HEADS[h])}}
    (OUTDIR / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def main_v2():
    """Run 1's four arrays copied, and time from the text of the windows."""
    n = W.load()[1]["windows"]
    arrays = {}
    for h in RUN1_HEADS:
        src = OUT / "weak_labels" / f"{h}.npy"
        if not src.exists():
            sys.exit(f"{src} not found: v2 reuses run 1's weak labels (in the Colab bundle, or weak_labels.py)")
        arrays[h] = np.load(src)
        if len(arrays[h]) != n:
            sys.exit(f"{src} has {len(arrays[h]):,} rows, the windows {n:,}")
    out = np.full(n, -1, dtype=np.int8)
    t0 = time.time()
    for rows, texts in W.target_texts():
        out[rows] = [vote(time_votes(t), HEADS["time"]) for t in texts]
        print(f"  time: {rows[-1] + 1:,} / {n:,} windows, {time.time() - t0:.0f}s", flush=True)
    arrays["time"] = out
    save({h: arrays[h] for h in HEADS}, n)


def main():
    if MODEL == "v2":
        return main_v2()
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
    save(arrays, n)


if __name__ == "__main__":
    main()
