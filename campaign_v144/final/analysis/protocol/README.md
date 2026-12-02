# Data-protocol checks

`REPORT.md` is the record of these checks as written when the checks ran; the results ledger hashes it, so it is kept
unedited. Read it with these notes:

- **The leakage audit:** the "fixed copy" `verify_no_leakage_fixed.py` it describes is shipped as
  `tools/verify_no_leakage.py` (sha256 d0a47164…). Against the copy that wrote `logs/fixed_verify_no_leakage.log`, only
  its docstring and check labels, its import path and default `--tmp` folder, and one summary line printed when a whole
  set is blocked were changed; the checks are the same.
- **Not shipped:** the older release script (sha256 704b7cad…), the staging scripts (`stage_release_layout.py`,
  `stage_fixed_extra.py`), `logs/audit_script_sha256.txt`, `provenance_sha256.json` and the dry run
  `task5_inputs_dryrun.json` named in the logs and the report are working files of the build machine.
- **Blocked without the captures:** C5 and G5 read the per-shot captures listed in `DATA_MANIFEST.csv`; without them
  the audit reports those checks BLOCKED.
- **P-numbers** in the report are paragraphs of our draft of that date.
- **"Paper statements these runs contradict"** lists wording of that draft, not of the paper. Every item was corrected
  before the paper was finished. Appendix B gives the rows each model trains on and lists the choices made on test rows,
  including the augmentation channel fit on rows 0–3,999. The map refit is given as −0.016 ± 0.042 points (mean ±
  s.d., five seeds), with the deployed seed's −0.08 points beside it.
- **"What the release would need to ship"** was the to-do list for this repository. Its scripts and logs are shipped,
  and its data files are shipped or listed in `DATA_MANIFEST.csv`.
