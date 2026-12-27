# Release verification · v2.0.0

The numerical files here are the submitted outputs. Reproduction checks were run in a separate working directory on 27 December 2026, with Python 3.12 and assertions enabled.

- The forward and backward threshold checks agreed on 3,000 generated tables. The single-target comparisons with minimax also passed.
- The budget audit passed 1,906 cases. The set-cover and binary reductions passed 46 and 738 instances respectively.
- The C program enumerated 1,228,156 symmetry orbits representing 4,294,967,263 tables. Its five-field output matched the corresponding census.csv rows exactly.
- The random-batch CSV matched byte for byte. The sharp and crosscheck outputs matched the supplied text files.
- The notebook was replayed with a headless figure renderer in place of IPython display. All three figures rendered and the last example returned fixed cost 7, one-target cost 5 and threshold 2. The archived notebook is unchanged.
- The survey and benchmark summaries were recomputed from the submitted CSV files. The full timed PyDataset survey and machine-dependent timings were not rerun for this release.

Run `shasum -a 256 -c SHA256SUMS` from the repository root on macOS, or `sha256sum -c SHA256SUMS` on Linux, to check the 31 current study files and the complete submitted archive. Extract Array_Supplement_S1.zip separately to recover all 48 files in their original layout.
