"""Model and training settings in one place, so every script uses the same numbers.

The encoder is a small BERT-style transformer (~20M parameters). Its input is one "window": the target sentence with
the sentence before and after it as context, laid out as

    [CLS] previous sentence [SEP] target sentence [SEP] next sentence [SEP]

Each token also gets a segment id (0 = previous, 1 = target, 2 = next; [CLS] counts as target), so the model knows
which sentence it is labeling. 96.7% of windows fit in 128 tokens (tokenizer_report.md); longer ones lose context
first, never the target sentence.
"""
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = Path(__file__).resolve().parent
OUT = MODEL_DIR / "out"
TOKENIZER = OUT / "tokenizer.json"
SENTENCES = ROOT / "sp493" / "analysis_full" / "sentences.csv.gz"       # local only (third-party text)
WINDOWS = OUT / "windows"                                                 # local only (token ids of that text)
CHECKPOINTS = OUT / "checkpoints"                                         # local only
SCORES = OUT / "scores"                                                   # local only (per-sentence outputs)

PAD, UNK, CLS, SEP, MASK = 0, 1, 2, 3, 4                                  # fixed by tokenizer.py

# The four questions the model answers about each sentence, and their categories (same names as the coding guides
# and sp493/validation/score_ai_talk.py, so human labels plug in unchanged).
HEADS = {
    "about_ai": ["0", "1"],
    "tone": ["positive", "neutral", "negative"],
    "specificity": ["quantified", "concrete", "vague"],
    "actuality": ["realized", "planned", "hypothetical"],
}
CONTENT_HEADS = ["tone", "specificity", "actuality"]                     # only asked when the sentence is about AI


@dataclass
class ModelConfig:
    vocab_size: int = 16000
    max_len: int = 128
    d_model: int = 384          # width of every token vector
    n_layers: int = 8           # transformer blocks
    n_heads: int = 6            # attention heads per block (384 / 6 = 64 dims each)
    d_ff: int = 1536            # hidden size of each block's feed-forward network (4 x d_model)
    n_segments: int = 3         # previous / target / next
    dropout: float = 0.1
    n_sections: int = 2         # prepared remarks / Q&A, given to the heads next to the sentence vector

    def to_dict(self):
        return asdict(self)


@dataclass
class PretrainConfig:
    batch_size: int = 128
    steps: int = 40000          # ~1 pass over the 5.4M windows at batch 128
    lr: float = 5e-4
    warmup: int = 2000
    weight_decay: float = 0.01
    mask_prob: float = 0.15     # BERT recipe: 15% of tokens chosen; of those 80% -> [MASK], 10% random, 10% kept
    eval_every: int = 2000
    save_every: int = 2000      # ~5 min on a Colab GPU: a crash loses at most this much. Each save is ~250 MB and
                                # Drive keeps replaced files in its trash, so saving more often fills the quota
    holdout_frac: float = 0.005 # windows kept out of training to measure masked-word accuracy
    seed: int = 20261122


@dataclass
class FinetuneConfig:
    batch_size: int = 64
    weak_steps: int = 6000      # stage 1: heads trained on rule-based weak labels
    human_epochs: int = 8       # stage 2: each cross-validation fold trained on human labels
    lr_encoder: float = 3e-5
    lr_heads: float = 1e-3
    folds: int = 5              # grouped by firm, so a firm's sentences are never in both train and test
    seed: int = 20261122
    weak_per_class: dict = field(default_factory=lambda: {"about_ai": 60000, "content": 20000})
