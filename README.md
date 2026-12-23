# zhl16c-gf-verify — code, Lean proofs and data

[![arXiv](https://img.shields.io/badge/arXiv-2612.05016-b31b1b.svg)](https://arxiv.org/abs/2612.05016) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24740273.svg)](https://doi.org/10.5281/zenodo.24740273)

Companion archive for the paper by Hiroki Fukui (2026), *Do dive planners keep their own gradient factors? An audit of four open-source decompression codes with Lean-proved endpoint theorems*. Preprint: [arXiv:2612.05016](https://arxiv.org/abs/2612.05016).

See also [zhl16c-rattle](https://github.com/hirokifukui/zhl16c-rattle), a later and separate repository: a no-decompression limit verified in Rattle, with a machine-checked proof that two of the 16 entries in OSTC4's 10 s nitrogen table are wrong. It is not part of the paper.

The paper fixes a reference model — Bühlmann ZHL-16C with gradient factors (GF) — together with a scorer whose verdicts are backed by Lean proofs and interval arithmetic, and uses it to audit open-source decompression planners against their own GF settings: where a planner's schedule leaves its GF line, which line of code causes it, and what changes when that line is changed. This archive contains everything behind the paper's numbers, tables and figures.

- **`audit/`** — the audit of four open-source planners at pinned commits (dive-deco, OSTC4, hwOS, Subsurface): drivers that run each planner on a 720-profile grid, observation builds that log the planner's own internal state, comparison builds that change one line at a time, the scoring and impact analyses, a conformance test that any planner can be checked with, and the committed outputs. `audit/run_all.sh` rebuilds dive-deco, OSTC4 and hwOS from their pinned commits and recomputes every score and analysis; Subsurface is rebuilt only with `WITH_SUBSURFACE=1` (by default its saved schedules are reused). See `audit/README.md`.
- **`lean/`** — Lean 4 development (16 library modules under `lean/Deco/`, collected by `Deco.lean`; `Audit.lean` prints the axioms of the 110 audited declarations): when endpoint ceiling checks certify a constant-rate ascent at every instant (fixed GF: always; linearly interpolated GF: under the rate condition 2cv ≥ k(a + cA₀)); the certified GF of a plan as a finite endpoint maximum; for a fixed anchor and segments that meet the rate condition wherever the GF varies, the compliant (GF_low, GF_high) region as finitely many endpoint half-planes; the departure-state rule. Every audited declaration depends only on `propext`, `Classical.choice` and `Quot.sound`.
- **`lean_logs/`** — clean build, axiom audit and source checksums of `lean/`.
- **`scripts/`** — the reference planner and the certified scorer (`maxgf.py`, outward-rounded interval arithmetic with mpmath; the same file as `audit/code/reference/maxgf.py`), with the analyses of chamber data for 43 dive-computer models, published no-decompression-limit tables, executed original programs (DecoTengu 0.14.1 and Baker's `gfdeco.f`), reconstructions, a sampled dive log and a counterexample. Each script writes its output next to it; the outputs are committed.
- **`paper/`** — the manuscript, its tables and figure captions, and the scripts that draw Figures 1–4 and Tables 1–5 from `audit/results/` and check every number quoted in the text against those outputs (`check_numbers.py`).
- **`figures/`** — Figures 1–4 of the paper (PDF and PNG), written by `paper/make_figures.py`.
- **`supplement/`** — Supplementary Files S1–S7 (`supplement/README.md` lists them with the commands behind each); `supplement/figures/` holds Figures S1–S4 of the reference planner; `supplement/reference_planner/` holds the reconstruction outputs, sources, sensitivity analysis and reversal grid behind `scripts/`.

## Requirements

- Python 3.12 or 3.13 with `mpmath` (`pip install -r requirements.txt`). The outputs of `scripts/` were produced with mpmath 1.4.1 and those of `audit/` with 1.3.0; re-scoring the largest audit series with 1.4.1 gives byte-identical scores and impact files. `numpy` and `matplotlib` for the figures.
- For `audit/`: git and network access to GitHub (the planners are cloned at the commits in `audit/code/UPSTREAM_PINS.txt` and are not redistributed here), a C compiler (gcc), Rust/Cargo for dive-deco, and optionally `qtbase5-dev libxml2-dev libxslt1-dev libgit2-dev` to rebuild Subsurface (`WITH_SUBSURFACE=1`).
- For `scripts/`: GNU Fortran for Baker's `gfdeco.f` and the DecoTengu 0.14.1 source distribution (see `supplement/README.md`).
- Lean 4 and Mathlib at the versions pinned in `lean/lean-toolchain` and `lean/lake-manifest.json`.

## Reproducing

- Audit: `bash audit/run_all.sh /absolute/path/to/workdir` (about 70 minutes on two cores). It ends by checking every expected output (`check_outputs.txt`), running the conformance self-test, writing `audit_table.txt` and `impact_summary.txt`, and copying the outputs into `workdir/results/` in the layout of `audit/results/`; `assemble_results.txt` lists, file by file, whether each is identical to the committed copy. The paper scripts below can then be run on `workdir/results` instead of `audit/results`.
- Scripts: run the command block of `supplement/README.md` from the repository root.
- Paper: `python3 paper/make_figures.py audit/results figures`, `python3 paper/make_tables.py audit/results > paper/tables.md`, `python3 paper/check_numbers.py audit/results paper/manuscript.md` (see `paper/README.md`).
- Lean: `cd lean && lake build && lake env lean Audit.lean`, and compare with `lean_logs/`.

## Reference protocol

ZHL-16C coefficient set 1b, N₂ fraction 0.79, water vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar, tissues at surface equilibrium at the start. The audit also scores each planner with its own constants; every scored row records the model condition it used. Verdicts concern the stated model, not physiological safety. Audit results are for the pinned commits run on a host computer; they make no claim about any released firmware build, device or graphical program.

## Citation

See `CITATION.cff`. Please cite the paper and this archive: https://doi.org/10.5281/zenodo.24771510 (Zenodo, version 1.0.3; all versions: https://doi.org/10.5281/zenodo.24740273).

## Licence

Licences apply per directory and file; `NOTICE` lists third-party material.

- MIT (`LICENSE`): the author's original code — `scripts/*.py`, `paper/*.py`, `supplement/figures/*.py`, `lean/`, and in `audit/` the scorer, analyses, conformance test, trial scripts and the dive-deco drivers and patches (`audit/code/reference/`, `audit/code/analysis/`, `audit/code/trials/`, `audit/code/divedeco/`, `audit/conformance/`, `audit/run_all.sh`).
- GPL-3.0-or-later (`audit/code/ostc4/LICENSE`, `audit/code/hwos/LICENSE`): the harnesses, observation and comparison patches and generators for OSTC4 and hwOS, which are built together with those GPL-3.0-or-later programs.
- GPL-2.0-only (`audit/code/subsurface/LICENSE`): the Subsurface driver, shims and comparison patches, which are linked with Subsurface's core (SPDX `GPL-2.0` in its sources).
- CC BY 4.0 (`LICENSE-CC-BY-4.0`): the author's original text, figures and analysis outputs, as listed there.
- Third-party source materials keep their own terms (see `NOTICE`).

These licences apply to different parts of the archive; they are not alternatives.
