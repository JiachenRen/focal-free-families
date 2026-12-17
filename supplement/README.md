# Improved exponential bounds for binary focal-free families

Jiachen Ren · Southwest Petroleum University, China

[ORCID 0009-0003-6606-5413](https://orcid.org/0009-0003-6606-5413)

## Reproduce the checks

Extract the entire supplement. From the directory containing this guide, run the following commands with Python 3.9 or later and assertions enabled. Both tests use only the standard library.

```
python -B checks.py
python -B incidences.py
```

Compare the output with [verification.txt](verification.txt). On arXiv, the TeX file is one level above this guide. From the directory containing the TeX file, build the 5-page paper by running the following command twice with the packages listed in the source.

```
pdflatex -no-shell-escape -halt-on-error focal-free.tex
```

## Scope

The general argument is a written proof. The tests check the numerical implications and finite examples. The sharper rate uses the published constant-weight bound of McEliece, Rodemich, Rumsey and Welch in the form of Theorem 7 of Chailloux and Debris-Alazard’s preprint.

- `checks.py` checks the two elementary comparisons by integer powers. It bounds logarithms by rational intervals for the rates and verifies the 1,506-bit consequence with exact binomial coefficients. It checks 3,258 induced graphs and 101,232 parity cases.
- `incidences.py` tests the two counts in Theorem 2 together. Each group has a single mask shared by all centers. For four small families the script enumerates the mask tuples and every linear coloring of the labels, then repeats with distinct colors. It checks the private-set count for the original masks, including padding and the case of zero-size blocks. Failures count each center at most once per tuple and coloring. A deficient success is a center that passes all mask searches but still lacks the full collection of disjoint changes.

## Rights

The author’s text is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The author’s Python scripts are available under the [Apache License 2.0](LICENSE). Third-party material retains its original terms.
