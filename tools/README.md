# tools/

Top-level scripts for the replay apparatus, the test subsets, the synthetic-data generator and the leakage audit.
Run them from the repository root.

## Leakage audit: `verify_no_leakage.py`

```
python tools/verify_no_leakage.py
```

The audit re-derives every link between the data files from the raw bytes, using per-row hashes of the raw files. It
groups its 29 checks into seven sets:

| Set | Checks | What it establishes |
|---|---|---|
| A | 1 | The training and test pools share no row. |
| B | 5 | The 20,000-row subset is exactly the indexed rows of the test split, with their labels, and none of them is in the training pool. |
| C | 5 | The domain maps were fit on rows 1,000–1,599 of the subset. Every scored set, read from the per-shot result files themselves, is disjoint from those rows, and the reported fidelities are those of the sets without them. |
| D | 6 | Each mapped training row, on both readout paths (FIR path for NN_axi, boxcar path for NN_live), equals the map applied to its raw row with the recorded coefficients, and no mapped row matches a test row, raw or through the same map. |
| E | 5 | The synthetic generator's fit pool (training rows 10,000–109,999) is disjoint from the training rows and from the whole test split. |
| F | 2 | The deployed map coefficients equal the label-free fit, not the per-class fit (which needs labels). |
| G | 5 | The 100,000-row replay set matches its manifest, its first 20,000 rows are the subset in the same order, and the NN_live runs cover every row once, with the scored set sharing no row with the map-fit rows. |

Every check prints what it tests. A check whose inputs are missing is reported BLOCKED rather than failing: download
Zenodo record 14427490 into the repository root for the dataset arrays; `DATA_MANIFEST.csv` lists the other inputs.
The script exits 0 only when all 29 checks pass; a failed or blocked check makes it exit 1.

The audit checks rows and coefficients. It cannot detect a design choice made on scored rows; those choices are
listed in Appendix B of the paper.

The run behind the paper, with all 29 checks passing, is `campaign_v144/final/analysis/verify_no_leakage.log`.
