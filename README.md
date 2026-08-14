# A Horizon Curve Is a Mean, Not a Mechanism

Repeated Runs Reveal Persistent Agent Failures

**Atharva Parande** — Noema Research Laboratory, Pune · Department of Computer
Science, MIT-ADT University

Manuscript: [`paper/paper.pdf`](paper/paper.pdf) · Source: [`paper/paper.tex`](paper/paper.tex)

---

## Summary

Agent time-horizon evaluations average success across tasks of different
lengths. The derivative of the resulting curve is sometimes read as a within-run
failure hazard, but one binary outcome per task identifies only a
cross-sectional mean — it cannot separate fresh attempt noise from persistent
task difficulty. With `n` attempts on an identical task, the success count
identifies exactly the first `n` moments of its latent success probability, so
two attempts identify an exact first-retry law. Across repeated HCAST runs for
15 evaluated model–scaffold systems, mean repeat persistence is 0.706, and the
average observed second-attempt gain is 0.054 against 0.209 under fresh draws.

## Repository layout

```
paper/
  paper.tex              Complete single-file manuscript (text, tables,
                         appendix and bibliography all inline)
  paper.pdf              Compiled manuscript, 16 pages, US Letter
  main.tex, appendix.tex Modular sources used by the build
  generated/             Numeric macros and tables read by the manuscript
  figures/               Vector figures
  references.bib         Bibliography
  build_standalone.py    Regenerates paper.tex from the modular sources

analysis/
  make_story_figures.py  Regenerates every figure and the numeric macros
  figure_style.py        Shared plotting style
  common.py              Model ordering and labels
  results/               Machine-readable analysis outputs the figures read
```

## Building the manuscript

Requires a TeX distribution with `pdflatex` and `bibtex`.

The single-file version needs no bibtex pass; the bibliography is inline:

```bash
cd paper && pdflatex paper && pdflatex paper
```

The modular sources build the identical document:

```bash
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

`paper.tex` is generated from the modular sources by `build_standalone.py`, so
the two cannot drift apart.

## Regenerating figures and numbers

Requires Python 3.11+ with the packages in `requirements.txt`.

```bash
python3 analysis/make_story_figures.py
```

This rewrites `paper/figures/*.pdf` and `paper/generated/core_macros.tex` from
the outputs in `analysis/results/`. Every number quoted in the manuscript is a
macro from that generated file, so no headline value is typed by hand.

## Data

The underlying run records are METR's public Time Horizon 1.1 release and are
not included in this repository; task definitions and human baselines follow the
HCAST paper (arXiv:2503.17354). The figure and number pipeline runs from the
precomputed outputs in `analysis/results/`.

## License

Code is released under the MIT License ([`LICENSE`](LICENSE)). The manuscript
text and figures are © Atharva Parande; all rights reserved pending publication.
