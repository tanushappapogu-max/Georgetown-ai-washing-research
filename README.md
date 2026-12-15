<div align="center">

<p><img src="docs/assets/georgetown-header.png" width="430" alt="Georgetown Hoyas G and Georgetown University wordmark"></p>

<h1>AI Diffusion in Corporate Earnings Calls</h1>

<p><strong>Evidence from the Magnificent Seven and the S&amp;P 493, 2021–2026</strong></p>

<p>
  <a href="sp493/README.md"><img src="https://img.shields.io/badge/S%26P_493-Study-041E42" alt="S&amp;P 493 study"></a>
  <a href="EARNINGS_CALL_SCOPE.md"><img src="https://img.shields.io/badge/Mag_7-Study-041E42" alt="Magnificent Seven study"></a>
  <a href="sp493/figures_nov13/SPEAKER_NOTES.md"><img src="https://img.shields.io/badge/Results-Figures-63666A" alt="Research figures"></a>
  <a href="sp493/model/README.md"><img src="https://img.shields.io/badge/Transformer-Trained-63666A" alt="Transformer trained"></a>
</p>

<p>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3776AB?logo=python&amp;logoColor=white" alt="Python"></a>
  <a href="https://pytorch.org/"><img src="https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&amp;logoColor=white" alt="PyTorch"></a>
  <a href="https://scikit-learn.org/"><img src="https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&amp;logoColor=white" alt="scikit-learn"></a>
  <a href="https://pandas.pydata.org/"><img src="https://img.shields.io/badge/pandas-150458?logo=pandas&amp;logoColor=white" alt="pandas"></a>
</p>

<p>
  <a href="#study-design"><img src="https://img.shields.io/badge/Complete_Transcripts-10%2C509-041E42?style=flat-square" alt="10509 complete S&amp;P 493 transcripts"></a>
  <a href="#selected-results"><img src="https://img.shields.io/badge/Measured_Calls-10%2C491-041E42?style=flat-square" alt="10491 measured S&amp;P 493 calls"></a>
  <a href="#context-aware-classifier"><img src="https://img.shields.io/badge/Encoder-20.4M_parameters-63666A?style=flat-square" alt="20.4 million parameter encoder"></a>
</p>

<p>
  <a href="#study-design">Study design</a> ·
  <a href="#selected-results">Results</a> ·
  <a href="#context-aware-classifier">Model</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#repository-guide">Repository</a> ·
  <a href="#scope-and-limitations">Limitations</a>
</p>

</div>

## Introduction

How does AI enter the language of corporate management, and how does that language spread beyond the technology companies that initially drove it?

This project examines AI-related discussion in quarterly US corporate earnings calls before and after the public release of ChatGPT (November 30, 2022). Two complementary studies use the same frozen rule-based AI filter to track the volume, timing and vocabulary of AI discussion. A context-aware classifier is being developed to supplement the keyword measure.

The research is about **AI diffusion in corporate discourse**. Mentions are not evidence of actual deployment, and ChatGPT is a timing marker, not a treatment. The repository contains ongoing research, rather than a published paper.

## Study design

| | Magnificent Seven | S&P 493 |
| --- | --- | --- |
| Universe | Alphabet, Amazon, Apple, Meta, Microsoft, Nvidia, Tesla | Frozen universe of the other 493 companies |
| Calendar quarters | 2021 Q4–2026 Q2 | 2021 Q1–2026 Q2 |
| Coverage | 133 expected calls; source and unit exclusions apply | 10,509 complete transcripts of 10,536 quarters with a call (99.7%) |
| Primary measurement | Frozen AI keyword filter | Same frozen filter |
| Documentation | [Frozen Mag 7 scope](EARNINGS_CALL_SCOPE.md) | [S&P 493 research guide](sp493/README.md) |

The S&P 493 coverage ledger contains 10,846 company-quarter slots; not all have an earnings call. The saved analysis below covers **10,491 measured calls across 487 firms**, a separate count from transcript acquisition coverage.

### Measurement workflow

1. Assemble the firm-quarter universe and record transcript coverage, provenance and source quality.
2. Parse earnings calls into units and identify prepared remarks and Q&A.
3. Apply the shared [frozen filter](filter_earnings_calls.py), retaining numerator and denominator counts.
4. Aggregate call-level AI shares by period, sector and vocabulary; examine source agreement and sensitivity.
5. Evaluate measurement quality against expert-coded sentences and develop a context-aware secondary measure.

Core AI share is the percentage of call sentences matching a core AI term, averaged across calls. Caption segments and sentence-like machine-transcribed units have separate comparability constraints. See the [frozen scope](EARNINGS_CALL_SCOPE.md) and [measurement documentation](sp493/README.md).

## Selected results

<p align="center">
  <a href="sp493/obsidian_meeting/assets/fig_a_core_share_by_quarter.png"><img src="sp493/obsidian_meeting/assets/fig_a_core_share_by_quarter.png" width="95%" alt="Quarterly core AI share for all, technology and non-technology S&amp;P 493 calls"></a>
</p>

The November analysis finds that core AI language increased substantially across the S&P 493, including outside technology. The following figures come from the saved [pre/post summary](sp493/analysis_full/summary_pre_post.csv), not from the untrained transformer.

| Measure (mean call-level share) | Before ChatGPT | From ChatGPT onward | Ratio |
| --- | ---: | ---: | ---: |
| Core AI sentence share | 0.1341% | 1.3363% | 9.965× |
| Broader AI sentence share | 0.7416% | 2.1276% | 2.869× |
| AI word share | 0.0114% | 0.1045% | 9.150× |

The estimated core-share difference is **1.2022 percentage points** (reported 95% interval: 1.0214–1.3903). These are descriptive, keyword-based estimates; the timing comparison is not a causal effect.

### Two waves of AI discussion

<p align="center">
  <a href="sp493/figures_nov13/01_two_waves.png"><img src="sp493/figures_nov13/01_two_waves.png" width="95%" alt="Two waves of firms establishing AI as a regular earnings-call topic"></a>
</p>

### Sector diffusion and vocabulary

<table>
<tr>
<td width="50%"><a href="sp493/figures_nov13/03_sector_diffusion.png"><img src="sp493/figures_nov13/03_sector_diffusion.png" width="100%" alt="AI discussion across sectors"></a></td>
<td width="50%"><a href="sp493/figures_nov13/05_vocabulary_relay.png"><img src="sp493/figures_nov13/05_vocabulary_relay.png" width="100%" alt="Changes in generative AI and agent vocabulary"></a></td>
</tr>
<tr><td align="center">Sector diffusion</td><td align="center">Generative AI and agent vocabulary</td></tr>
</table>

Explore the [complete S&P 493 figure set](sp493/figures_nov13), [figure notes](sp493/figures_nov13/SPEAKER_NOTES.md) and [extended Mag 7 figures](figures_calls_extended). The figure sets reflect their documented historical analysis snapshots.

## Context-aware classifier

<p align="center">
  <a href="sp493/model/figures/architecture_pipeline.png"><img src="sp493/model/figures/architecture_pipeline.png" width="100%" alt="Classifier data preparation, pretraining, weak labels, expert labels, evaluation and corpus scoring pipeline"></a>
</p>

The secondary model is a custom **20.4-million-parameter transformer**, trained in the planned protocol using earnings-call language rather than relying solely on a general-purpose pretrained classifier. It was trained on December 11, 2026 (run 1). A disclosed second run (v2, December 13) adds human labels for tone and actuality and an exploratory future / present / past head; it is reported next to run 1, never in its place.

<p align="center">
  <a href="sp493/model/figures/architecture_model.png"><img src="sp493/model/figures/architecture_model.png" width="78%" alt="Transformer encoder and classification heads"></a>
</p>

| Component | Configuration |
| --- | --- |
| Tokenizer | 16,000-token BPE |
| Encoder | 8 transformer blocks |
| Hidden width | 384 |
| Attention heads | 6 |
| Input | Target sentence + neighboring context |
| Prepared windows | 5,169,766 |

The architecture implements heads for AI relevance, tone, specificity and actuality. Only AI relevance is the primary planned model endpoint; tone is exploratory. Actuality has human labels only in the second run (165 sentences), specificity has none and is not reported, and the second run's time head is trained from rules alone.

| Stage | Status |
| --- | --- |
| Tokenizer, context windows and weak labels | Prepared |
| Expert coding | 900 sentences; 888 linked to S&P 493 corpus |
| Training and evaluation implementation | Prepared and rehearsed on a tiny model |
| Full pretraining, cross-validation and scoring | Run 1: December 11, 2026. Second run (v2): December 13, 2026 |

On the 888 expert-coded in-corpus sentences, the model reaches F1 = 0.920 out of fold (95% interval 0.890 to 0.947), against 0.889 for the **core keyword filter**: no clear difference (+0.031, interval -0.001 to +0.064). The evaluation uses firm-grouped five-fold cross-validation; expert labels are from a single coder who is also an author, with no inter-coder reliability yet. The second run's tone and actuality heads agree only moderately with human codes (kappa about 0.32).

See the [model design and status](sp493/model/README.md), the results of [run 1](sp493/model/results/eval_report.md) and [the second run](sp493/model/results_v2/eval_report.md), the [December 13 figures](sp493/figures_dec13/README.md), and the [Colab training notebook](sp493/model/colab_train.ipynb).

## Quick start

```bash
git clone https://github.com/tanushappapogu-max/ai-washing-research.git
cd ai-washing-research
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
```

Rebuild the saved meeting figures using committed aggregate tables and any required local inputs:

```bash
python sp493/figures_nov13/make_figures.py
python sp493/figures_nov13/make_wave_table.py
```

See the [S&P 493 guide](sp493/README.md) for the full data and measurement rebuild. Access to this private repository and local transcript files is required for the complete workflow.

## Repository guide

| Path | What it is |
|---|---|
| `filter_earnings_calls.py` | The AI sentence filter both studies use. Frozen: its SHA-256 is pinned in `sp493/ENVIRONMENT.txt`, and the S&P 493 scripts refuse to run if it changes |
| `sp493/` | The S&P 493 study: universe, transcript collection, coverage ledger, AI measure, figures, validation and models. See `sp493/README.md` |
| **Mag 7 study** | |
| `EARNINGS_CALL_SCOPE.md`, `earnings_call_scope.py` | Frozen scope (Gate 1) and the code that checks it |
| `earnings_calls/` | Raw Mag 7 transcripts per firm, acquisition log, manifest |
| `earnings_calls_ai_only/` | The filter's sentence-level output on those transcripts |
| `build_earnings_call_canonical.py`, `earnings_calls_canonical/`, `earnings_calls_canonical_extended/` | Canonical dataset (sentences, passages, call units), Gate 4 validation, and the version extended with `earnings_calls_pre2022_extra/` |
| `analysis_calls/`, `figures_calls/`, `figures_calls_extended/` | Analyses (time series, FinBERT tone, topic network, old vocabulary) and their figures |
| `obsidian_vault/` | Obsidian vault of the Mag 7 results |
| **Labeling tools** | |
| `ANNOTATION_CODEBOOK.md`, `annotation_prompt.md`, `label_schema.py`, `llm_annotate.py`, `blind_annotation/` | Label definitions and the annotation tooling from the earlier SEC-filing phase, reused for call labeling |
| `export/` | Earlier SEC-filing outputs; `export/ai_washing_10-K.csv` is the 10-K comparison in `analysis_calls/02_finbert_tone.py` |
| **Everything else** | |
| `docs/` | `METHODS_FACTS.md` (verified methods facts), `PROJECT_EXPLAINED_SIMPLE.md` (plain-language overview), `README_TANUSH.md` and `TASK.md` (Nov 2026 handoff and task list) |
| `tests/` | Unit tests: `python -m unittest discover -s tests` |
| `archive/` | Superseded material (the SEC 8-K vs 10-K pipeline, one-off scripts, old prompts). See `archive/README.md` |

## Data access and reproducibility

`.gitignore` keeps these local:

- **Third-party transcript text** and anything built from it, such as the sentence file and the coder sheets. The list is in `sp493/README.md`.
- **Caches:** `cache/`.
- **Training labels:** `derived/`, the SEC-passage labels used in `analysis_calls/03_finetune_predict.py`.
- **The Python environment:** `.venv/`.

## Scope and limitations

- The keyword measure captures AI discussion, not verified AI adoption, misrepresentation, productivity or causal effects.
- Transcript source composition changes over time. Coverage, source-agreement and unit-type checks are essential.
- The frozen dictionary has a known ambiguity: NIM can denote net interest margin in banking rather than NVIDIA's product. The S&P 493 appendix provides a sensitivity column; the filter fix is still pending.
- Mag 7 caption segments cannot be pooled silently with sentences; the fiscal/calendar mapping and coverage rules are documented in the frozen scope.
- Human coding currently comes from one expert coder; full transformer evaluation and independent coding are unfinished.

For details, consult [methods facts](docs/METHODS_FACTS.md), [frozen study scope](EARNINGS_CALL_SCOPE.md), [S&P 493 guide](sp493/README.md), and [model status](sp493/model/README.md).
