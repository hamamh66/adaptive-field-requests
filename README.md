# Adaptive field requests for batch identification

Exact solvers and audits for identifying a batch of b unknown rows of a table when one paid field request returns that field's value for every row in the batch, with positions known. The code computes the least worst-case adaptive cost A_b, the cheapest fixed separating cost D and the leaf width w(R), and verifies the saturation theorem, the subadditivity bracket D/A_1 ≤ b* ≤ w(R) and the weighted selector formula.

## Contents
- `check.py` — recurrence solver, independent tuple-search solver, examples and the full three-bit audit (448 table/batch checks).
- `expected.txt` — reference output of `python3 check.py`.
- `make_figure.py` — reproduces `cost_curves.pdf` (requires matplotlib).
- `Adaptive_Field_Requests.ipynb` — self-contained notebook with all experiments and the figure.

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
