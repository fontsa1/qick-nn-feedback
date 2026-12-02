# archive

Files no result of the paper depends on. They are kept as records and are not maintained: paths inside them point to
where the files sat before they moved here, and most of their inputs are not shipped, so most of them do not run.

| Folder | What it holds |
|---|---|
| `campaign_v143/` | The campaign of the earlier build v1.43: runners, its results ledger and number check, and a few of its results. The v1.44 ledger keeps only the row template, `campaign_v143/final/analysis/v143_results.json`, outside this folder |
| `paper_notes/` | The v1.43 results ledger and its exemptions |
| `vivado_scripts_v1.43/` | The v1.43 build in our own Vivado project: block-design edit (stage 1), implementation (stage 2) and their supervisor. `vivado_scripts/v1.43/from_qick/` is the same flow applied to QICK's project, which made v1.44 |
| `draft_tools/` | Tools that kept the results ledger's exemptions in step with the draft while it was written (`make_v144_exempt.py` wrote the first `paper_notes/v144_exempt.tsv`, which is now kept by hand) and a search for NN_axi captures (`t4_find_axi.py`) |
| `holm_history/` | Earlier Holm families, one per draft revision. `campaign_v144/final/analysis/stats/holm_paper.py` computes the family the paper prints |
| `audit_fixes/R13/` | Classifies the failing setup endpoints of an earlier build (v1.40L10) from a Vivado dump that is not shipped |
| `campaign_v140/` | Aligned captures of the v1.40 runs, read by `campaign_v140L1/live20k_stats.py` for the earlier builds' scored sets |
