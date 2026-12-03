# Paper — manuscript, tables, figures and number check

| File | Content |
|---|---|
| manuscript.md | the manuscript |
| tables.md | Tables 1–5, written by `make_tables.py` |
| figure_captions.md | captions of Figures 1–4 |
| make_tables.py | Tables 1–5 from `audit/results/` |
| make_figures.py | Figures 1–4 from `audit/results/` (written to `figures/`) |
| check_numbers.py | computes each number quoted in the manuscript from `audit/results/` (violation counts and margins of every series, the OSTC4 own-constant series and where its remaining violations sit, first-stop ceilings, hwOS and Subsurface internal states, impact sizes, certified GF and DCS counts of the trials, the number of mistyped table entries), formats it as the manuscript states it, and requires that text to appear; exit 1 if any is missing |

Run from the repository root (Python with mpmath; matplotlib for the figures):

    python3 paper/make_tables.py audit/results > paper/tables.md
    python3 paper/make_figures.py audit/results figures
    python3 paper/check_numbers.py audit/results paper/manuscript.md     # 45 checks

`make_figures.py` imports `maxgf.py` from `audit/code/reference/` (located from the script itself) for Figure 4. After `bash audit/run_all.sh WORKDIR`, pass `WORKDIR/results` instead of `audit/results`.
