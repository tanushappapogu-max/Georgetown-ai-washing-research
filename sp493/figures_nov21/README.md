# figures_nov21: diffusion numbers for the paper

Regenerate everything in this folder from the repo root:

```
python sp493/figures_nov21/make_figures.py        # waves, lags with bootstrap CIs, Table A1, Mag 7 Table 1, figures
python sp493/validation/build_sample_v2.py        # validation sample v2 (needs the local-only sentences.csv.gz)
```

The first command needs only committed files. The second needs `sp493/analysis_full/sentences.csv.gz`, which
`python sp493/analysis_full/run_measure.py` writes (about 30 minutes; transcript text, never committed).

Definitions, inputs and outputs are in the docstring of each script. Results and the comparison with the
Nov 13 numbers are in `REPORT.md`. `figures_nov13/` is read for the comparison and never written.
