# Adaptive field requests for batch identification

Exact solvers and audits for identifying a batch of b unknown rows of a table when one paid field request returns that field's value for every row in the batch, with positions known. The code computes the least worst-case adaptive cost A_b, the cheapest fixed separating cost D and the leaf width w(R), and verifies the saturation theorem, the subadditivity bracket D/A_1 ≤ b* ≤ w(R) and the weighted selector formula.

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
