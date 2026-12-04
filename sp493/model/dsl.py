"""Bias correction with the human sample (design-based supervised learning, Egami et al. 2023).

The model scores every sentence, but no model is perfect, and its mistakes need not be the same before and after
ChatGPT. The coded sample tells us how far off it is, and DSL adds that back:

    corrected mean = (model's average over ALL sentences)
                   + (weighted average, over the CODED sentences, of human label minus model score)

The weights are the sampling weights from the coding keys (population / sample size of each stratum), so the
correction is unbiased even though the sample over-weights rare strata. Unit weights v let the same formula target a
call-average share (each sentence weighted 1 / (sentences in its call x calls)) instead of a pooled sentence share.
The confidence interval resamples coded sentences within their strata (bootstrap), so it includes the uncertainty
from having only a few hundred human labels.
"""
import numpy as np


def dsl_mean(pred_sum, v_sum, y, f, w, v=None):
    """pred_sum = sum over the population of v_i * f_i; v_sum = sum of v_i (= N for plain sentence shares).
    y, f, w (and v) are arrays over the coded units: human label, model score, sampling weight (and unit weight)."""
    y, f, w = (np.asarray(a, dtype=float) for a in (y, f, w))
    v = np.ones_like(y) if v is None else np.asarray(v, dtype=float)
    return pred_sum / v_sum + np.sum(w * v * (y - f)) / v_sum


def dsl_ci(pred_sum, v_sum, y, f, w, strata, v=None, reps=2000, seed=20261122, level=0.95):
    """Point estimate and bootstrap interval, resampling coded units within each stratum."""
    y, f, w = (np.asarray(a, dtype=float) for a in (y, f, w))
    v = np.ones_like(y) if v is None else np.asarray(v, dtype=float)
    strata = np.asarray(strata)
    est = dsl_mean(pred_sum, v_sum, y, f, w, v)
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    draws = np.empty(reps)
    for r in range(reps):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
        draws[r] = dsl_mean(pred_sum, v_sum, y[idx], f[idx], w[idx], v[idx])
    lo, hi = np.quantile(draws, [(1 - level) / 2, 1 - (1 - level) / 2])
    return est, lo, hi
