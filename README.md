# Streaming neural-network qubit readout with feedback on QICK

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24762728.svg)](https://doi.org/10.5281/zenodo.24762728)

Code, firmware sources and results behind the qick feedback classifier project
([github.com/fontsa1/qick-nn-feedback](https://github.com/fontsa1/qick-nn-feedback)). The paper's results come from
build **v1.44** on the Xilinx RFSoC 4x2 (XCZU48DR) running QICK (tProc v2); folders of earlier builds are kept where
current scripts read them (see the layout below).

The work builds on [16]: G. Di Guglielmo et al., "End-to-end workflow for machine-learning-based qubit readout with QICK
and hls4ml", IEEE Transactions on Quantum Engineering (arXiv:2501.14663), code at
[fastmachinelearning/ml-quantum-readout](https://github.com/fastmachinelearning/ml-quantum-readout). Its recorded
readout data (B. Du, Zenodo, [doi:10.5281/zenodo.14427490](https://doi.org/10.5281/zenodo.14427490), CC BY 4.0) is the
data both classifiers are trained and tested on, and both use its network family (N → 4 → 1, ternary QKeras), retrained
by us. It is built on QICK ([openquantumhardware/qick](https://github.com/openquantumhardware/qick); Stefanazzi et al.,
Rev. Sci. Instrum. 93, 044709, 2022) and hls4ml
([fastmachinelearning/hls4ml](https://github.com/fastmachinelearning/hls4ml)).

- **NN_live**, a streaming classifier on the readout's decimated stream, whose decision drives a pulse gate (`dac_gate`)
  on signal generator 0 and the tProc. Its segment of the loop is 18.1 ns. The measured loop latency, from the window's
  last ADC sample to the gated pulse back at the ADC, is 173.9 or 175.9 ns depending on the bitstream load (two load
  groups), of which about 100 ns are converters and cable (`paper_notes/V144_RESULTS.md`, Loop latency).
- **NN_axi**, a buffer-readback variant of [16]'s wrapper: it runs free on the 100 MHz PL clock with its trigger tied
  to 1, reads the readout buffer's readback after each shot, and writes its result to BRAM, where the host reads it.
  [16]'s own deployment instead taps the live readout stream on the readout clock and starts on the tProc trigger. The
  wrapper `neural_net4_tlast/firmware/NN_axi.cpp` is derived from the `NN_axi.cpp` of [16]'s code (signed sample
  reading, TLAST restart, capture mode, a ring buffer of results, counters).

Run every script from this folder's root; paths in the scripts are relative to it. Some folder names are historical
(`campaign_v140L1/`, `campaign_v143/`, `audit_fixes/`); the `R<n>` in `audit_fixes/R<n>/` is only a folder label. The
paths below say what each one holds. `archive/` holds material no result of the paper depends on (see its README).


## Paper → repository

Every hardware and analysis number in the paper's text is a row of the results ledger, `paper_notes/V144_RESULTS.md`,
which names its source file (see "Reproducing the paper's numbers"). The figures and tables are not shipped as images
or LaTeX; this table names the shipped script and values file behind each one. A file marked (manifest) is a capture
listed in `DATA_MANIFEST.csv`, not in the repository.

| Float | Script | Values and inputs |
|---|---|---|
| Fig. 1, system overview | (diagram) | none |
| Fig. 2, replay apparatus | `campaign_v144/final/analysis/fig4_lags_v144.py` | `fig4_lags.log`; (a), (c) read `replay20k_A.npy` and `data/test20k_real_X.npy` (both manifest), `data/test20k_real_y.npy` and `calibration/k2_loopback.npy`, `c2_loopback.npy`; (b) `campaign_v144/final/board2/A_phrst_probe_v144.json` |
| Fig. 3, recorded data and noise | `campaign_v144/final/analysis/fig3_data_noise.py` | `fig3_data_noise.npz`, `fig3_values.json`; reads the public dataset |
| Fig. 4, window length vs fidelity | `campaign_v144/final/analysis/linear_v144.py` | `linear_v144_A.json` (window trade-off); reads `replay20k_A.npy` (manifest) |
| Fig. 5, NN_live | (diagram) | segment times from `campaign_v144/final/analysis/loop_groups_values_v144.json` |
| Fig. 6, low-latency readout path | `campaign_v144/final/fig7/make_fig7_v144.py` | `fig7_values_v144.json`, `fig7_capture_{A,B}_v144.npz`; (b) markers read `fig7_sweep_{A,B}_v144.npz` (manifest) |
| Fig. 7(a), loop segments | `campaign_v144/final/analysis/loop_groups_data_v144.py` | `loop_groups_values_v144.json`; reads `campaign_v144/final/latency/{reloads,cold}/` |
| Fig. 7(b), slack sweep | `campaign_v144/final/fig8b/make_fig8b_v144.py` | `fig8b_values_v144.json`, `{A,B}_gate_probe_box.npz` |
| Table 1, related systems | none | this work's row comes from ledger rows; the other rows are quoted from the cited works |
| Table 2, fidelity | `campaign_v144/final/analysis/stats/table2_99400.py` | replay rows: `table2_99400.json`, `v144_stats.json`; offline rows: `audit_fixes/R5/evaluate_results.json`, `results/task51_raw_reference.json` |
| Table 3, resources and latency | none | `firmware_v1.44/reports/v1.44_routed_util_hier.rpt`, `v1.44_routed_utilization.rpt`, `v1.44_routed_timing.rpt` |


## Layout

| Path | What it holds |
|---|---|
| `rtl/` | **Our RTL**, the eight modules the build adds to QICK's design: `live_window_gate.v` (window gate in front of NN_live), `boxcar_tap.v` (low-latency decimation), `dac_gate.v` (pulse gate on the DAC stream), `live_res_cdc.v` (decision clock crossing), `trig_sync.v` (classify-trigger synchronizer), `seg_stamp.v` / `rf_tap.v` (timestamps and taps for the latency measurement), `live_rec_wreg.v`; and the CDC constraint (`constraints/live_res_cdc.xdc`). Copies of the files the build script reads from `neural_net4_live/` and `neural_net4_live576/`, identical byte for byte |
| `firmware_v1.44/` | The block design as built (`d_1.bd`: QICK's design with our delta), the bitstream (`OG_build_v1.44.bit`, sha256 `986c861a83be8d01d72db967af894e3d01de2b1c861021d1b5821bc183d7b7c6`), hardware handoff (`.hwh`) and the Vivado build log |
| `neural_net4_live576/rtl/`, `neural_net4_live576/constraints/`, `neural_net4_live/rtl/` | Where the build script reads our RTL and constraint from (`rtl/` holds the same files); also `live_res_axis.v`, which the build does not use, and two unused variants of the CDC constraint |
| `neural_net4_live576s/` | NN_live HLS source (`firmware/NN_live.cpp`), C testbench and vectors, Vitis HLS scripts, hls4ml config, ROM generator; packaged core `NN_live 1.5` (zip) with its C-sim and synthesis logs |
| `neural_net4_tlast/` | NN_axi HLS source (hls4ml network + wrapper), testbench, scripts, synthesis reports; packaged core `NN_axi 1.41` (zip) |
| `vivado_scripts/v1.43/from_qick/` | Building our design from QICK's: `nnqick_from_qick.tcl`, the block-design delta, and the implementation script. These made v1.44 |
| `audit_fixes/RB_prep/sim/`, `audit_fixes/RB_prep/hls/rtl_sim/` | RTL simulation: custom blocks against reference models (`final_regression.sh`), and window gate + NN_live kernel on a continuous stream (`run_tb.sh`) and on a stream with gaps, one valid sample in 2 or 3 cycles or a random half (`run_tb_gap.sh`), with logs |
| `scaling_study/` | Multi-classifier resource count (`resource_scaling.py`) and out-of-context timing runs (`run_ooc*.tcl`, `rtl/`); findings (`FINDINGS.md`, from the v1.41 reports; the v1.44 recheck is `v144/FINDINGS_v144.md`) |
| `host/` | Board-side server: `nnqick_server.py` (same as `start_nameserver.ipynb`). This holds the QICK metadata patches for the added blocks, the `NNQickSoc` class and the Pyro server |
| `board_tools/` | Host tools: deploy and verify a bitstream, Jupyter access, server start, calibration storage |
| `notebooks/` | Notebook versions of the main workflows (see Notebooks below) |
| `tools/` | Top-level scripts: replay-channel calibration (`run_calibration.py`), replay (`run_loopback.py`), test subsets (`make_test_subsets.py`, and `build_test100k_real.py` for the full 100,000-row set), the train/test leakage audit (`verify_no_leakage.py`), the synthetic-data generator (`qubit_synth_lib.py`, `generate_*.py`), and the on-board scoring harness |
| `calibration/` | Replay-channel calibration (`k.npy`, `c.npy`: the active pair, written by `run_calibration.py`) and the two label-free domain maps (`k2_loopback.npy` / `c2_loopback.npy` on the FIR path, `box_domain_map.json` on the boxcar path) |
| `data/` | Labels and manifests of the test subsets and replays (`test20k_real_*`, `test100k_real_y.npy`, `loopback20k_real_*`, `domain_calib_y.npy`); the arrays themselves are regenerated or fetched into this folder (see Data) |
| `results/` | Small result files that the analyses read back (three-way comparison, calibration ablation, raw reference) |
| `analysis_scripts/diagnostics/` | Every board measurement: fidelity scoring, bit-exact checks, loop latency, tProc path, boxcar check, functional suite, safety tests, drift |
| `analysis_scripts/analysis/`, `analysis_scripts/characterization/` | Offline analyses: fixed-point emulator, linear baselines, calibration ablation, three-way comparison; readout-path characterization |
| `analysis_scripts/bd_delta/` | Generates our block-design delta from QICK's design and checks that QICK's design plus the delta matches ours |
| `campaign_v144/` | The v1.44 data campaign: both boards at once (`run_all.sh`, per board `run_6_3.sh`), second board session (`run_board2*.sh`), 3 h drift (`run_drift_full.sh`), reload and cold-start latency (`run_loads.sh`), and the offline analyses (`run_analyses.sh`); `env.sh` holds the settings they share |
| `campaign_v144/final/` (`latency/`, `tests/`, `board3/threshold/`, `inloop/arms/`, `analysis/{offline,stats,protocol}/`) | Also the measurements and checks added after the main campaign: further loads and stability, carrier, jitter, shot spacing, the on-chip logit check, QICK's threshold feedback, the pulse-gain arms, the offline studies, the statistics (Holm) and the data-protocol audit; `campaign_v144/final/README.md` lists them |
| `firmware_v1.44/reports/`, `firmware_v1.44/variants/`, `rtl/sim/`, `scaling_study/v144/` | Timing reports of the routed v1.44 design; two variant builds with their board runs (tProc at 245.76 MHz, an LDA core in NN_live's place); clock-crossing simulations; the v1.44 scaling recheck |
| `audit_fixes/R18/`, `audit_fixes/R9/`, `audit_fixes/R3_R2/`, `audit_fixes/R10/`, `campaign_v140L1/` | In-loop campaign, synthetic-data study, linear baselines, fixed-point scoring, architecture and window sweeps (scripts called by the campaign and the analysis) |
| `audit_fixes/R18_full/` | The in-loop analysis on all 99,400 rows per board (`analyze_full.py`; its six per-shot inputs are in `DATA_MANIFEST.csv`) |
| `audit_fixes/R5/` | The retrain of [16]'s released network: `train_exact.py` (its header lists every setting taken from [16]'s `train.ipynb`: seed, window [100, 500), architecture, optimizer, early stopping, all 900,000 training rows), our recipe rerun on raw data (`reproduce_ours.py`), [16]'s released checkpoints scored on the same split (`eval_ref_checkpoints.py`, needs a clone of [16]'s code), the scoring (`evaluate.py` → `evaluate_results.json`), the run order (`run_all.py`), the per-run logs and outputs (`logs/`, `runs/`) |
| `audit_fixes/R14/`, `audit_fixes/R8_R1/` | Stored results that generators read: the noise-model separations quoted in Appendix B (`R14/noise_model_table.json`), the matched-filter truncation curves (`R8_R1/out/`) |
| `analysis_scripts/acquisition/` | Training-set construction (domain maps) and model training/export (`export_signed_domain_model.py`) |
| `models/` | The three deployed networks: NN_live on the boxcar path (`..._w576_box`), NN_live on the FIR path (`..._w576`), NN_axi (`model_v140_200k_...`) |
| `campaign_v144/final/analysis/` | Analysis of the v1.44 data, and the results ledger: `make_v144_ledger.py` writes `paper_notes/V144_RESULTS.md`, `check_paper_v144.py` checks a draft's numbers against it |
| `paper_notes/` | The results ledger (`V144_RESULTS.md`, generated) and the written exemptions of the paper's numbers that are not ledger rows (`v144_exempt.tsv`: paragraph, number, status, reason), which `check_paper_v144.py` reads |
| `campaign_v143/` | The results ledger's row template (`final/analysis/v143_results.json`), which sets the rows and their order |
| `archive/` | Material no result of the paper depends on: the v1.43 campaign and build scripts, draft-editing tools, the earlier Holm families, and earlier-build captures |

## Environment

Python 3.12 (we used 3.12.9 on Windows 11). `requirements.txt` pins the host packages we used; install them with
`pip install -r requirements.txt`. Its comments name what pip does not install:
- Vivado and Vitis HLS 2023.1;
- g++ for the bit-accurate emulator (MSYS2 ucrt64 on Windows, expected at `C:/msys64/ucrt64/bin` or at `MSYS_BIN`);
- Git Bash for the campaign `.sh` scripts.

They also record the software on the boards.

## Data

The recorded readout traces are the public dataset of [16], Zenodo record 14427490
([doi:10.5281/zenodo.14427490](https://doi.org/10.5281/zenodo.14427490)). They are not in this repository.
`DATA_MANIFEST.csv` lists every data file the scripts read that is not shipped, with its size and sha256 and one of
three notes:
- **"public dataset file of [16]"**: one of the dataset's four arrays, unchanged; the note gives Zenodo's MD5, which
  our copy matches;
- **"derived from the public dataset"**: download the record, or regenerate the file from it;
- **"large data; archive separately"**: the board captures behind the results, too large for the repository. They are
  in the data record on Zenodo, [doi:10.5281/zenodo.24771165](https://doi.org/10.5281/zenodo.24771165) (CC BY 4.0).
  Unzip each of its archives at the root of this repository; the archives keep the files' paths.

Where the files go:
- **Repository root:** the dataset's four arrays (`0528_X_train_0_770.npy`, `0528_y_train_0_770.npy`,
  `0528_X_test_0_770.npy`, `0528_y_test_0_770.npy`), and the arrays built from them: the domain-mapped training sets,
  the synthetic sets (`x_50k*`, `x_synth_v2`, `Phi*`) and `X_2_padded_11k`. Scripts read them from the root.
- **`data/`:** the test subsets (`test20k_real_X.npy`, `test100k_real_X.npy`). Their labels and manifests are shipped
  there. `python tools/make_test_subsets.py` writes `test20k_real` from `0528_X_test_0_770.npy`. `test100k_real` is
  the whole test split: its first 20,000 rows are `test20k_real`, and `test100k_real_manifest.json` lists the source
  row of every row (`source_indices`) and the sha256 of both arrays.

The generator scripts are in `tools/` (`generate_*.py`, synthetic data) and `analysis_scripts/acquisition/`
(`build_domain_calibrated_training_set.py`, `build_box_training_set.py`, the domain-mapped training sets).

## Rebuilding the firmware

Tools: Vivado and Vitis HLS 2023.1; QICK firmware sources at commit `779dffa`
([openquantumhardware/qick](https://github.com/openquantumhardware/qick), firmware version 0.2.420, MIT licence). We
use QICK's IP unmodified, together with its `qick_tprocv2_4x2_standard` constraints (`ios.xdc`, `timing.xdc`).

Our design is QICK's standard tProc v2 design for the RFSoC 4x2 with our blocks added. You build QICK's design with
QICK's own scripts, and then one script of ours turns it into ours.

The simulation and build helper scripts read the tool locations from the environment: `VIVADO_BIN` (the `bin` folder
of Vivado 2023.1), `QICK_SRC` (a QICK checkout at commit `779dffa`) and, for the scripts of the earlier v1.43 build,
`QICK_V143_DIR` (that build's Vivado project folder). A script stops and names the setting it needs when one is unset.

1. **QICK's project.** Check out QICK at commit `779dffa`, then run its project script:
   ```
   cd firmware/projects/qick_tprocv2_4x2_standard
   vivado -mode batch -source proj.tcl
   ```
   This makes `top/top.xpr` with block design `d_1`. You don't need to build QICK's bitstream. Use a full checkout:
   QICK's IP cores pull shared sources from `firmware/hdl/` and `firmware/common_ip_files/`, and IP generation fails
   if those folders are missing. On Windows, keep the
   checkout at a short path (for example `C:\qick`). Vivado fails on paths longer than 260 characters, and QICK's IP
   paths are deep.
2. **Our design on top.** From this repository's root:
   ```
   vivado -mode batch -source vivado_scripts/v1.43/from_qick/nnqick_from_qick.tcl -tclargs <QICK>/firmware/projects/qick_tprocv2_4x2_standard/top/top.xpr <new folder>
   ```
   This saves QICK's project as a new project in `<new folder>` and leaves QICK's own project unchanged. It then
   installs the two HLS cores from their zips, adds our RTL and the CDC constraint, and applies
   `nnqick_bd_delta.tcl` to the block design. Use forward slashes in both paths.
3. **Implementation.** From `<new folder>`, run
   `vivado -mode batch -source <repo>/vivado_scripts/v1.43/from_qick/build_nnqick.tcl`. It's the flow we ran
   (`archive/vivado_scripts_v1.43/build_v1.43.tcl`), with the same checks, constraints, directives and reports, adapted
   to QICK's design name. It writes `OG_build_v1.43.bit` and `.hwh`.

These three steps made the paper's firmware, v1.44: the script's outputs, renamed `OG_build_v1.44`. The scripts sit in
`vivado_scripts/v1.43/` because the design is v1.43's; v1.44 is the build they produced from QICK's project.

**What the delta changes in QICK's design** (`vivado_scripts/v1.43/from_qick/nnqick_bd_delta.tcl`):
- Removes the time tagger and its DMA path.
- Changes six QICK settings:
  - The tProc core clock (`clk_core`) runs at 200 MHz instead of 245.76 MHz.
  - The tProc gets a fourth input port, which receives NN_live's result.
  - Readout 0's broadcaster gets a third output, which feeds the boxcar.
  - The DDR4 buffer is 512 bits wide.
  - The AXI interconnect has five more outputs.
  - The DMA SmartConnect has one fewer input.
- Adds our blocks and wiring, and sets the address map.

We checked the result in Vivado. QICK's design at `779dffa` plus the delta matches our v1.43 block design in every
cell, every setting, all connectivity and the whole address map. The only differences are the instance-name prefix
(`d_1_` instead of `OG_build_`), one unconnected net stub, and two internal address exclusions inside QICK's AXI
interconnect. None of them changes the hardware.

**The exact design.** `firmware_v1.44/d_1.bd` is the block design as built for v1.44. It doesn't depend on QICK's
project scripts, only on QICK's IP repository at `779dffa`, so it still works if a later QICK release reorganises its
standard design. To use it, create a project for `xczu48dr-ffvg1517-2-e` with board part
`realdigital.org:rfsoc4x2:part0:1.0`. Add QICK's `firmware/ip` and the two cores as IP repositories, add our RTL (the
eight files in `rtl/`), add the block design, then QICK's `ios.xdc` and `timing.xdc` and our
`rtl/constraints/live_res_cdc.xdc`.

**HLS cores (optional).** The packaged cores are included. To rebuild them, run `vitis_hls -f csim_live.tcl`,
`csynth_live.tcl` and `export_live.tcl` in `neural_net4_live576s/`, and the `*_tlast.tcl` scripts in
`neural_net4_tlast/`.

`analysis_scripts/bd_delta/diff_bd.py` repeats the check above. Regenerating the delta from the two block designs also
needs the export of our v1.43 block design, which is not shipped.

The v1.44 build meets all setup and hold constraints at sign-off (WNS 0.000 ns, WHS 0.010 ns; paper Table 3). One
bus-skew constraint misses: on the decision's crossing into the DAC domain (`live_res_cdc_1`), the skew is 2.352 ns
against the 2.000 ns set in `rtl/constraints/live_res_cdc.xdc` (slack −0.352 ns). In RTL simulation of the crossing at
491.52 MHz (`rtl/sim/tb_cdc_skew.sv`, logs in `rtl/sim/logs/`), 4.0 ns of skew corrupted none of 3,000 results and 4.5
ns corrupted 664; at the two clock phases simulated the first corruption is at 4.08 and 4.27 ns (`run_sweep.txt`,
`run_phase.txt`). The destination takes the data bits two clock edges after it captures the toggle, so the crossing
tolerates about two destination periods of skew; the 2.000 ns bound is a margin target at about half of that. No
corrupted result appeared in the bit-exact or in-loop runs on either board. The routed timing, utilization and bus-skew
reports are in `firmware_v1.44/reports/` (`v1.44_routed_*.rpt`); they are the v1.44 build's (the build scripts are
v1.43's, so the checkpoint inside them is named `v1.43_routed.dcp`).

## Running on a board

PYNQ image on the RFSoC 4x2, with QICK installed. Copy `firmware_v1.44/OG_build_v1.44.bit` and its `.hwh`
to the same folder on the board (by default `/home/xilinx/jupyter_notebooks/`) and run `host/nnqick_server.py` there,
or open `host/start_nameserver.ipynb` in the board's Jupyter, with `QICK_NS_HOST` set to the board's address and
`QICK_BITFILE` to the bitstream's path if it is elsewhere. Host scripts reach the board through
Pyro4 (`QICK_NS_HOST`) and its Jupyter server (`PYNQ_JUPYTER_PASSWORD`, default `xilinx`). The server notebook on the
board is expected as `start nameserver.ipynb`; set `QICK_SERVER_NB` if yours has another name. The replay channel is a
coax cable on the same board from signal generator 0's DAC output to readout 0's ADC input (paper Sec. IV); the scripts
use these two channels. Calibrate with `tools/run_calibration.py`, then follow `campaign_v144/run_all.sh`.

The campaign runners read their settings from `campaign_v144/env.sh`: the two boards' addresses (`QICK_BOARD_A`,
`QICK_BOARD_B`, required), the folder with the bitstream (`QICK_TOP`, default `firmware_v1.44`), the build timestamp the
board must report (`QICK_BANNER`, read from the `.hwh` by default, so a rebuilt bitstream needs no edit) and `PYTHON`.
Hand runs of the diagnostics also read `QICK_LIVE_N` (576 for the deployed build) and `QICK_TAG` (the build tag in
output file names, default `v144`). The campaign uses two boards; the single-board steps (`run_6_3.sh A`,
`run_drift_full.sh B`, ...) run alone. The addresses `10.1.9.26` (board A) and `10.1.4.105` (board B) that appear in
logs, result files, file names and the older scripts are our boards on a private lab network; set your own. The latency
study's cold starts need a power cycle by hand: `campaign_v144/README.md` gives the procedure.

We ran the scripts on Windows 11 with Git Bash. The v1.44 campaign scripts change to `$REPO_ROOT`, or to the repository
root found from their own path. Python scripts run from the repository root; the HLS Tcl scripts run in their own
folder (`neural_net4_live576s/`, `neural_net4_tlast/`) and `scaling_study/` scripts as their docstrings say. The host
library is `qick` 0.2.414 (`requirements.txt`); the firmware is built from QICK's sources at `779dffa` (firmware
version 0.2.420), and `host/nnqick_server.py` patches the library's metadata for the added blocks.

## Reproducing the paper's numbers

From the repository root, with `PYTHON` set to your interpreter:
1. **Data.** Fetch the dataset (see Data), then `python tools/make_test_subsets.py` (it will not overwrite the
   shipped subsets without `--force`) and
   `python tools/build_test100k_real.py --src-dir . --manifest-dir data --out data`.
2. **Train/test leakage audit.** `python tools/verify_no_leakage.py`. It lists every check and what it tests; a check
   whose inputs are missing is reported BLOCKED, and the script exits non-zero if any check fails or is blocked (see
   `tools/README.md`). The run behind the paper is `campaign_v144/final/analysis/verify_no_leakage.log`.
3. **Analyses of the campaign data.** `bash campaign_v144/run_analyses.sh` (log in `campaign_v144/final/analysis/`).
   The paired statistics are in `campaign_v144/final/analysis/stats/` (run order in `campaign_v144/final/README.md`).
4. **Results ledger.** `python campaign_v144/final/analysis/make_v144_ledger.py` writes `paper_notes/V144_RESULTS.md`
   (it overwrites the shipped copy); `--verify` is the read-only check against its sources. Without the board
   captures of `DATA_MANIFEST.csv` it rechecks 260 of the 274 results and lists the rest as not rechecked; with the
   data record unzipped (see "Data") it rechecks all 274.
   `check_paper_v144.py <draft.txt>` checks a draft's numbers against it.

Other READMEs: `campaign_v144/README.md` (running the campaign, cold starts), `campaign_v144/final/README.md` (what
each result folder holds), `campaign_v144/final/latency/README.md`, `campaign_v144/final/analysis/protocol/README.md`,
`firmware_v1.44/variants/README.md`, `tools/README.md`, `analysis_scripts/bd_delta/README.md`, the four
`neural_net4_*/README.md` and `archive/README.md`.

## Notebooks

`notebooks/` holds self-contained versions of the main workflows, written to be read, run and changed. Each one
carries its own code: nothing is imported from this repository, only numpy, scipy, matplotlib, qick and Pyro4, plus
TensorFlow, QKeras and hls4ml for the training ones. Run them from the `notebooks/` folder; they read data from the
repository root (`DATA_DIR = ".."`) and write to `notebooks/outputs/`.

| Notebook | Needs a board | What it does |
|---|---|---|
| `01_calibrate_replay_channel` | yes | Two-pass calibration of the DAC → coax → ADC loopback, (k, c) |
| `02_replay_recorded_traces` | yes | Shuffled, balanced test subset; predistort, replay, check the class structure survives |
| `03_train_and_export_classifier` | no | Domain map, ternary QKeras network with seed selection, hls4ml export with the firmware's precisions (reproduces the deployed models) |
| `04_bit_accurate_fixed_point` | no | Compile the hls4ml C++ model and compare it with floating point on replayed traces |
| `05_feed_forward_on_the_decision` | yes | The feedback loop: gate calibration, in-loop shots, pulse/gate/decision agreement, unsafe count, loop latency |
| `06_synthetic_readout_data` | no | The synthetic-data generator (reproduces the paper's set bit for bit with the pinned package versions) and what it misses |
| `07_readout_noise` | no | Noise statistics of the recorded data, matched-filter ceiling, decay test |
| `08_nn_live_and_nn_axi_results` | optional | NN_live and NN_axi fidelities from the campaign data, board and classifier comparisons, NN_live bit-exact check; optional live capture |


## Third-party components

The MIT licence in `LICENSE` covers this repository except for the third-party files listed in `NOTICE`:
- hls4ml's `nnet_utils` headers and the code hls4ml generated for our networks, and the Xilinx `ap_types` headers,
  under Apache-2.0 (`LICENSES/Apache-2.0.txt`);
- two QICK files, `audit_fixes/RB_prep/sim/buffer.sv` (RTL simulation) and
  `campaign_v144/final/fig7/qick_readout_fir.coe` (the readout FIR's coefficients, for Fig. 6), under QICK's MIT licence
  (`LICENSES/QICK-MIT.txt`). The firmware build takes QICK's IP from a QICK checkout and does not copy it; the block
  design and bitstream derived from QICK's design are listed in `NOTICE`;
- [16]'s `NN_axi.cpp` wrapper, from which ours is derived, used with its corresponding author's permission (`NOTICE`,
  item 4).

The recorded traces are the public dataset of [16] (B. Du, Zenodo record 14427490, CC BY 4.0); `data/` holds labels,
row indices and manifests selected from it.

`neural_net4_live576s/firmware/` is hls4ml output with one code edit, line 33 of `defines.h`: the logit type
`q_output_alpha_result_t` saturates (`AP_SAT`) where hls4ml's default wraps. No recorded shot reaches the wrap point
(|logit| ≥ 32), so the fresh hls4ml conversions the analysis scripts emulate give the same decisions on every shot. The
only other change is a corrected comment header in `weights/b6.h` (its values are as generated).


## How to cite

Cite the paper: S. Fontenot, Z. Pitts, Y. Li, "A Low-Latency Feedback Path on QICK for Neural-Network Qubit Readout"
(submitted to IEEE Transactions on Quantum Engineering). To cite this repository, use `CITATION.cff` (GitHub's "Cite
this repository" button) or the Zenodo archive, [doi:10.5281/zenodo.24762728](https://doi.org/10.5281/zenodo.24762728),
which always resolves to the latest release; `.zenodo.json` holds that record's metadata.
