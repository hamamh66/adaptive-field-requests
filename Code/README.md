# Shared-field batch identification
Exact thresholds for adaptive and fixed identification of a batch of records when one paid field returns its value for every record. H. Hamam. MIT licence for software.

Python 3.10 or newer. The solvers use the standard library only, the figures need Matplotlib, and the five-field census needs a C compiler. Run the scripts from this directory with assertions enabled. `Array_Batch_Threshold.ipynb` is self-contained and also runs in Colab.

## Solvers
| File | Content |
|---|---|
| `frontier.py` | Projection model, backward search, full minimax, forward budget search, catalogue reader |
| `compress.py` | Forward search on block types (`TypeSolver`) |
| `sharp.py`, `policy.py` | Covering formula and executable two-request policy for minimum keys of three fields |
| `extremes.py` | Address tables, binary set-cover reduction, greedy switching point |
| `random_batches.py` | Exact probability of a safe second request and the guarded policy |
| `census5.c` | Exhaustive census of binary tables with up to five fields |

    from compress import TypeSolver
    s = TypeSolver(rows, cost)      # distinct tuples, positive integer costs (default 1)
    s.D, s.cost_one(), s.threshold(12)[0]

A returned threshold of K+1 means that the threshold exceeds K.

## Reproduce
| Command | Output |
|---|---|
| `python test_solvers.py` | 3,000 random tables, type search against backward search and minimax |
| `python study.py` | 1,906 budget checks and `catalog.csv` |
| `python sharp.py` | tagged tables and catalogue subsets, compare with `sharp.txt` |
| `python reduction.py` | 46 instances of the reduction with D=3 |
| `python extremes.py` | address tables, answers-per-field bound, 738 instances of the binary reduction |
| `python crosscheck.py` | three- and four-bit and mixed census by backward search, compare with `crosscheck.txt` |
| `gcc -O3 -march=native census5.c -o census5 && ./census5 5` | five-field rows of `census.csv` (about one minute, 0.6 GB) |
| `python random_batches.py` | `random_batches.csv` |
| `python survey.py FOLDER` | `survey.csv` (up to 240 s and 3 GB per table, two processes) |
| `python survey_d3.py FOLDER` | `survey_d3.csv` |
| `python bench.py` | `synthetic.csv`, `scaling.csv` |
| `python hard.py FOLDER` | `hard.csv` (20 s per solver and table) |
| `python report.py` | the numbers quoted in the article |
| `python figures.py` | Figures 2 to 4 in `../Figures` |

FOLDER is the extracted CSV collection of PyDataset 0.2.0: run `pip download pydataset==0.2.0 --no-deps`, unpack the archive, then unpack `pydataset/resources.tar.gz`. The tables are not redistributed here. Time and memory limits can change which of the largest tables are solved. Times are in milliseconds and vary between machines.

## Data
`zone.tab` is the public-domain compatibility file of the IANA time zone database, frozen here for reproduction. In `catalog.csv`, key bit positions and witness row numbers start at 0 in lexicographically sorted tuples. The field order of each scenario is in `catalog()` in `study.py`. Prices and the request service are modelled.

`legacy/` contains the original solvers and audits, version 1.1.0 (doi:10.5281/zenodo.25311324), with their own README.
