# When does adaptive testing stop saving queries?

**Sharp thresholds and exact algorithms for batch identification**  
H. Hamam · Software v2.0.0 · MIT · [Zenodo version history](https://doi.org/10.5281/zenodo.25310304)

A paid query reveals one field for every indexed target in a batch. How large must the batch be before a fixed separating key is optimal in the worst case? This release accompanies the expanded research article submitted to *Array*. It preserves the numerical results as submitted.

[Open the notebook](Code/Array_Batch_Threshold.ipynb) · [Run in Colab](https://colab.research.google.com/github/hamamh66/adaptive-field-requests/blob/v2.0.0/Code/Array_Batch_Threshold.ipynb) · [Download Supplement S1](https://github.com/hamamh66/adaptive-field-requests/releases/download/v2.0.0/Array_Supplement_S1.zip)

## Reproduce the study

Use Python 3.10 or later with assertions enabled. Run the following from a clean checkout. The first three commands need only the Python standard library. Matplotlib is needed for the figures.

    cd Code
    python3 test_solvers.py
    python3 study.py
    python3 report.py
    python3 figures.py

Use a working copy because experiments can overwrite CSV files. For the full census, compile census5.c as described in the [reproduction guide](Code/README.md). The notebook includes the data and code for its default demonstration. It uses the stored five-field census by default. The survey uses the separately available PyDataset 0.2.0 collection. Runtime limits can affect how many tables are solved.

| Question | Implementation | Evidence |
| --- | --- | --- |
| What is the worst-case threshold? | frontier.py, compress.py, study.py | catalog.csv, test_solvers.py |
| What happens with a three-field key? | sharp.py, policy.py, reduction.py | sharp.txt, survey_d3.csv |
| Are the extremal constructions attained? | extremes.py, crosscheck.py | crosscheck.txt |
| How often is adaptation useful? | census5.c, random_batches.py | census.csv, random_batches.csv |
| How do the algorithms scale? | bench.py, hard.py, survey.py, survey_d3.py | synthetic.csv, scaling.csv, hard.csv, survey.csv |

## Numerical results

- Across 4,294,967,263 five-field binary tables, adaptation saves a request for one target in 37.3%. Among those tables, 98.2% lose that guarantee at two targets.
- Of 145 public tables with minimum key size at least three, 144 were solved within the study limits. Of those, 68 allow a saving and none has a threshold above five.
- In the 418-entry time-zone example, the worst-case threshold is two. About 89% of uniform batches of ten still admit a safe second query.

[Verification notes](Code/VERIFY.md) · [SHA-256 checksums](SHA256SUMS)

## Earlier version and provenance

The files in Code/ are the current study. The root-level Python scripts, Adaptive_Field_Requests.ipynb and root census.csv retain the earlier letter workflow. The two census files have different schemas. The exact [submitted S1 archive](Array_Supplement_S1.zip) includes all 48 original files, including Code/legacy/. Its copy of Code/README.md describes that archive layout. Software authorship is separate from the article byline. The software license covers the code. The included IANA zone.tab snapshot is public domain.

## Reproduce the letter (v1.1.0)

The letter is titled “A sharp batch-size threshold for adaptive versus fixed testing”. Use Python 3.10 or newer with assertions enabled, and Matplotlib for plotting. From this directory run

    python3 check.py | diff - expected.txt
    python3 distinct.py | diff - distinct_expected.txt
    python3 width_audit.py | diff - width_expected.txt
    python3 expanded.py | diff - expanded_expected.txt
    python3 figure2.py

The graph audit independently computes the width and independence number for all 1,099 labelled simple graphs on one to five vertices. The expanded audit writes census.csv. Its columns give the alphabet sizes, row count, fixed cost, one-target adaptive cost, unresolved leaf width, first saturating batch size and number of tables. Each row subset of size at least two is counted once, retaining field labels. The three spaces have 247, 65,519 and 262,125 tables. Figure 2 is regenerated as figure2.pdf.

The census is exhaustive. For an additional cross-check with the two original solvers, the two larger spaces each use 512 nonzero masks sampled without replacement with random.Random(607 + number of possible rows), discarding singletons. Rows are indexed in lexicographic order. Each check runs up to the smaller of half the row count rounded down and one past saturation. Direct tuple enumeration is limited to 8,000 assignments. The original notebook and make_figure.py reproduce the earlier three-bit analysis only.

## Original contents
- `check.py` — recurrence solver, independent tuple-search solver, examples and the full three-bit audit (448 table/batch checks).
- `expected.txt` — reference output of `python3 check.py`.
- `make_figure.py` — reproduces `cost_curves.pdf` (requires matplotlib).
- `Adaptive_Field_Requests.ipynb` — self-contained notebook with the original experiments and figure.

## Usage
Python 3.9 or newer, standard library only (matplotlib for the figure).

    python3 check.py | diff - expected.txt
    python3 make_figure.py

## Licence
MIT. See `LICENSE` and `CITATION.cff`.

## Distinct targets

Run the following command to compare the unrestricted solver with an independent search over ordered assignments without replacement.

    python3 distinct.py | diff - distinct_expected.txt

Each of two field cost vectors, (1,1,1) and (1,2,4), is checked on 896 table and batch combinations. For every subset of two to five rows of the three-bit cube, all feasible batch sizes are tested. For six to eight rows the audit runs through half the row count rounded down. The permutation search is exponential and intended for small cases. The notebook includes this experiment. All tables are generated locally.
