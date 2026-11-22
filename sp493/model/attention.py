"""Multi-head self-attention, written out step by step.

This is the one piece of the encoder that lets tokens look at each other. For each token we make three vectors:
  query  "what am I looking for?"
  key    "what do I contain?"
  value  "what do I pass on if someone looks at me?"
A token's output is a weighted average of every token's value, where the weights come from how well its query matches
each key (dot product, scaled by sqrt(head size), turned into probabilities with softmax). Padding tokens are masked
out so nothing attends to them.

"Multi-head": the d_model dimensions are split into n_heads smaller heads that each do this on their own, so one head
can track, say, which sentence a pronoun refers to while another tracks "model" next to "AI". Their outputs are joined
and mixed by one last linear layer.

tests/test_model.py checks this against PyTorch's built-in scaled_dot_product_attention. If you rewrite it yourself,
that test tells you whether your version computes the same thing.
"""
import math

import torch
from torch import nn


class MultiHeadSelfAttention(nn.Module):
    def __init__(self, d_model, n_heads, dropout=0.0):
        super().__init__()
        assert d_model % n_heads == 0, "d_model must split evenly across heads"
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model)        # one matrix makes queries, keys and values at once
        self.out = nn.Linear(d_model, d_model)            # mixes the heads back together
        self.drop = nn.Dropout(dropout)

    def forward(self, x, pad_mask=None, return_weights=False):
        """x: (batch, tokens, d_model). pad_mask: (batch, tokens), True where the token is padding."""
        b, t, d = x.shape
        q, k, v = self.qkv(x).chunk(3, dim=-1)                                # each (b, t, d)

        # split d into heads: (b, t, d) -> (b, heads, t, d_head)
        def heads(z):
            return z.view(b, t, self.n_heads, self.d_head).transpose(1, 2)
        q, k, v = heads(q), heads(k), heads(v)

        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d_head)            # (b, heads, t, t): query i vs key j
        if pad_mask is not None:
            scores = scores.masked_fill(pad_mask[:, None, None, :], float("-inf"))   # never attend to padding
        weights = torch.softmax(scores, dim=-1)                               # each row sums to 1
        weights = self.drop(weights)
        ctx = weights @ v                                                     # weighted average of values
        ctx = ctx.transpose(1, 2).reshape(b, t, d)                            # join the heads back: (b, t, d)
        y = self.out(ctx)
        return (y, weights) if return_weights else y
