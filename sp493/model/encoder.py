"""The encoder and the two models built on it.

Encoder           token + position + segment embeddings, then n_layers transformer blocks (pre-LayerNorm: normalize,
                  attend, add back; normalize, feed-forward, add back). Output: one vector per token.
MaskedLM          encoder + a layer that predicts hidden words. Used for pretraining on all 5.4M windows with no
                  labels: it learns call language, e.g. that "model" after "credit risk" is not "model" after "GPU".
AITalkClassifier  encoder + four heads that answer the study's questions from the [CLS] vector plus the
                  prepared-remarks / Q&A flag: about_ai (yes/no), and for AI sentences tone, specificity, actuality.
"""
import torch
from torch import nn

from attention import MultiHeadSelfAttention
from config import HEADS, PAD, ModelConfig


class Block(nn.Module):
    def __init__(self, c: ModelConfig):
        super().__init__()
        self.ln1 = nn.LayerNorm(c.d_model)
        self.attn = MultiHeadSelfAttention(c.d_model, c.n_heads, c.dropout)
        self.ln2 = nn.LayerNorm(c.d_model)
        self.ff = nn.Sequential(nn.Linear(c.d_model, c.d_ff), nn.GELU(), nn.Linear(c.d_ff, c.d_model))
        self.drop = nn.Dropout(c.dropout)

    def forward(self, x, pad_mask):
        x = x + self.drop(self.attn(self.ln1(x), pad_mask))     # tokens exchange information
        x = x + self.drop(self.ff(self.ln2(x)))                 # each token is processed on its own
        return x


class Encoder(nn.Module):
    def __init__(self, c: ModelConfig):
        super().__init__()
        self.c = c
        self.tok = nn.Embedding(c.vocab_size, c.d_model, padding_idx=PAD)
        self.pos = nn.Embedding(c.max_len, c.d_model)          # learned positions 0..max_len-1
        self.seg = nn.Embedding(c.n_segments, c.d_model)        # previous / target / next sentence
        self.drop = nn.Dropout(c.dropout)
        self.blocks = nn.ModuleList(Block(c) for _ in range(c.n_layers))
        self.ln = nn.LayerNorm(c.d_model)
        self.apply(_init)

    def forward(self, ids, segments):
        """ids, segments: (batch, tokens) integer tensors. Returns (batch, tokens, d_model)."""
        pad_mask = ids == PAD
        pos = torch.arange(ids.shape[1], device=ids.device)
        x = self.drop(self.tok(ids) + self.pos(pos)[None] + self.seg(segments))
        for blk in self.blocks:
            x = blk(x, pad_mask)
        return self.ln(x)


class MaskedLM(nn.Module):
    def __init__(self, c: ModelConfig):
        super().__init__()
        self.encoder = Encoder(c)
        self.transform = nn.Sequential(nn.Linear(c.d_model, c.d_model), nn.GELU(), nn.LayerNorm(c.d_model))
        self.bias = nn.Parameter(torch.zeros(c.vocab_size))

    def forward(self, ids, segments, predict_at=None):
        """predict_at: optional (batch, tokens) bool mask. When given, only those positions are scored against the
        vocabulary (the masked ones), which is ~7x less work than scoring every token. Returns (n, vocab) then,
        else (batch, tokens, vocab)."""
        h = self.encoder(ids, segments)
        if predict_at is not None:
            h = h[predict_at]
        h = self.transform(h)
        return h @ self.encoder.tok.weight.T + self.bias          # tied with the input embeddings


class AITalkClassifier(nn.Module):
    def __init__(self, c: ModelConfig, encoder: Encoder = None):
        super().__init__()
        self.c = c
        self.encoder = encoder if encoder is not None else Encoder(c)
        width = c.d_model + c.n_sections
        self.pool = nn.Sequential(nn.Linear(c.d_model, c.d_model), nn.Tanh())
        self.drop = nn.Dropout(c.dropout)
        self.heads = nn.ModuleDict({name: nn.Linear(width, len(cats)) for name, cats in HEADS.items()})

    def forward(self, ids, segments, section):
        """section: (batch,) 0 = prepared remarks, 1 = Q&A. Returns {head: logits (batch, n_categories)}."""
        cls = self.pool(self.encoder(ids, segments)[:, 0])              # the [CLS] token's vector
        flag = nn.functional.one_hot(section.long(), self.c.n_sections).to(cls.dtype)
        z = self.drop(torch.cat([cls, flag], dim=-1))
        return {name: head(z) for name, head in self.heads.items()}


def _init(m):
    if isinstance(m, (nn.Linear, nn.Embedding)):
        nn.init.normal_(m.weight, std=0.02)
        if isinstance(m, nn.Linear) and m.bias is not None:
            nn.init.zeros_(m.bias)
        if isinstance(m, nn.Embedding) and m.padding_idx is not None:
            with torch.no_grad():
                m.weight[m.padding_idx].zero_()


def count_params(model):
    return sum(p.numel() for p in model.parameters())
