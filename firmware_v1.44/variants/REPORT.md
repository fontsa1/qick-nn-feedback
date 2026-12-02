# Variant builds of v1.44: results

Each variant changes one thing from v1.44. Build 1 runs the tProc core at QICK's stock clock. Builds 2 and 2b put an
LDA core in NN_live's place; build 2b is the one run on the boards and used in the paper (Sec. IX-E). The paper gives
build 1's board numbers for scale only (Appendix C), because the build misses setup timing.

- **Board runs:** `RESULTS_BOARD_2026-11-18.md`, with the per-shot outputs under each build's `board/`.
- **Per-build detail:** per-clock timing, bus skew, utilization and sign-off lines are in `tproc245/build1_summary.md`
  and `lda_gate/build2_summary.md`, written by `summarize_build.py`; the routed reports are in each build's
  `reports/`. Block-design diffs are in each build's `bd_diff_vs_v144.md`; the LDA HLS results are in
  `lda_gate/HLS_REPORT.md`.
- **Toolchain:** Vivado / Vitis HLS 2023.1.
- **Bitstreams:** not shipped; the build scripts in each folder rebuild them. Their sha256 and banners are below.

| | build 1 `v1.44t245` | build 2 `v1.44lda` | build 2b `v1.44lda11` |
|---|---|---|---|
| Change from v1.44 | tProc core clock at stock 245.76 MHz (v1.44: 200 MHz) | NN_live replaced by `LDA_live` 1.0, weights in logic | NN_live replaced by `LDA_live` 1.1, weights in block RAM |
| Block-design diff | the six `/clk_core` parameters | one IP reference, `NN_live:1.5 → LDA_live:1.0` | one IP reference, to `LDA_live:1.1` |
| Routed setup: WNS / failing endpoints | −0.035 ns / 658 | −0.094 ns / 727 | **0.000 ns / 0** |
| Routed hold: WHS | +0.002 ns | +0.009 ns | +0.002 ns |
| Run on the boards | yes, for scale | no | yes |
| Bit sha256 | `0b5c89e82cc09944530e20914cf98983c8135e38930db42b561dae5482c79346` | `44f9f1deed55c096537be6278e1bbfc3139aefcb1077942af9d76eede5acaf73` | `b2416b0665f34aa1009b4b61ebe5d275c0973fb1df592ab44de00b0ade6bd76c` |
| Banner check string | `Nov 16 00:41:12` | `Nov 16 06:48:29` | `Nov 17 20:42:27` |

A post-route remedy (phys_opt AggressiveExplore, then route -tns_cleanup) closed neither build 1 nor build 2; its
reports are `tproc245/reports/v1.44t245r_routed_timing.rpt` and `lda_gate/reports/v1.44ldar_routed_timing.rpt`.

## Build 1: tProc core at 245.76 MHz

- **Why v1.44 runs the core at 200 MHz:** margin. The tProc's out-of-context run closed at 5.0 ns with WNS +0.422 ns,
  an implied Fmax of about 218 MHz, worst path D_MEM BRAM → reg_bank. The routed v1.44 core clock has +0.320 ns.
- **The core clock closes at 245.76 MHz** with +0.024 ns (WHS +0.012 ns). Its worst path is D_MEM RAMB36 →
  `reg_bank/sreg_dt_reg` (3.804 ns, 8 levels), the path the out-of-context run found.
- **The design misses setup by 35 ps, all in the 552.96 MHz readout clock `clk_adc0_x2`**, which v1.44 closes at
  0.000 ns. The failing endpoints are QICK's stock readout blocks (`axis_dyn_readout_v1_0/1/2`: 219, 261 and 142),
  then seg_stamp_0 (15), axis_avg_buffer (7), register_slice_2/3 (6), weighted_buffer (4), cdcsync (3) and
  live_res_cdc_1 (1). The worst path is RFADC `FABRIC_CLK` → `axis_register_slice_2/storage_data1_reg[25]_replica`.
  NN_live_0's worst path is at −0.001 ns. Bus skew of `live_res_cdc_0/1` is met (+1.211 / +0.985 ns).
- **Utilization:** LUT 252,209 / FF 284,732 / BRAM 500 / DSP 542. NN_live uses 1,342 LUT / 1,222 FF; the loop logic
  1,949 LUT / 4,329 FF.
- **Board results** (one load per board; `tproc245/board/`):

  | | Board A | Board B |
  |---|---|---|
  | QICK threshold feedback (FIR path), earliest clean margin | 501.6 ns | 501.0 ns |
  | tProc branch on the boxcar path, no-jump / jump form | 316.0 / 319.2 ns | 313.5 / 316.8 ns |
  | Gate loop L_50 | 176.16 ns | 173.78 ns |

- **Running it:** `qick_functional_test.py` checks for a 200 MHz core, so this build uses
  `tproc245/qick_functional_test_fcore.py` with `QICK_EXPECT_FCORE=245.76`.

## Builds 2 and 2b: an LDA core in NN_live's slot

### The model and its fixed-point form (both builds)

- **The model:** an LDA on the boxcar path's 576-sample window, fitted on training rows only (`lda_model.py`,
  `lda_fit_quant.py`):
  - class moments from rows [0, 180k) of `0528_X_train_box_calibrated`;
  - the ridge (1e-3, validation 96.145%) chosen on rows [180k, 200k);
  - the threshold from the training scores (t = −0.67194).
- **Fixed point:** 16-bit weights, round(w·2²²); exact integer I and Q accumulators; the decision is
  S ≥ floor(t·2²²)+1. `res_o` carries a saturated pseudo-logit, so the tProc threshold (fb_thr = 16) and the host
  rules are unchanged.
- **Interface:** ports, framing and the record layout are NN_live's. Header word 3 is "LDA1".
- **Quantization loss:** 1 flip against the float LDA in 99,400 on the headline mosaic, 1 on board A's full split and
  0 on board B's.

### Fidelity on the stored v1.44 windows (C simulation, n = 99,400 per set; `lda_gate/lda_csim_score.json`)

| Set | LDA fixed | LDA float | NN_live | NN_live − LDA [95% CI] | Exact p |
|---|---|---|---|---|---|
| Headline mosaic | 95.473 | 95.472 | 95.600 | +0.128 [+0.077, +0.179] | 1.0e-6 |
| Board A, full split | 95.466 | 95.465 | 95.547 | +0.081 [+0.030, +0.133] | 0.0022 |
| Board B, full split | 95.475 | 95.475 | 95.616 | +0.141 [+0.090, +0.192] | 8.5e-8 |

### Build 2: LDA_live 1.0, weights in logic (not run on the boards)

- **Core:** decides 8 cycles (14.5 ns) after the last sample; routed size 763 LUT / 669 FF / 2 DSP / 0.5 BRAM.
- **Timing:** design WNS −0.094 ns, worst path boxcar_tap → axis_avg_buffer_1. Most failing endpoints are QICK's stock
  readouts (dyn_readout_v1_0/1/2: 70, 303 and 200; register_slice_2: 12), then boxcar_tap_0 (7). The LDA core itself
  has 5, on the path n counter → 576-deep LUTRAM weight ROM → `LROM_U/q0_reg` (5 levels, −0.065 ns;
  `lda_gate/reports/v1.44lda_routed_NN_live_paths.rpt`).

### Build 2b: LDA_live 1.1, weights in block RAM (the build run on the boards)

- **Change from 1.0:** the weight ROM moves to block RAM with a read latency of 2 (`lda_gate/hls11/`). The core then
  decides 9 cycles after the last sample, as NN_live does, so the loop differs from v1.44 only in the classifier.
- **Verification:** C simulation is bit-exact against `lda_model.py` on all 200,000 stored v1.44 gate windows, and
  the RTL simulation (`rtl_sim/tb_lda.sv`) passes at 9 cycles.
- **Timing:** met, WNS 0.000 ns with 0 failing endpoints, WHS +0.002 ns
  (`lda_gate/reports/v1.44lda11_routed_timing.rpt`).
- **Utilization:** the core uses 361 LUT, 1.5 block-RAM tiles (one RAMB36 and one RAMB18) and 2 DSP
  (`lda_gate/reports/v1.44lda11_routed_util_hier.rpt`), against NN_live's 1,343 LUT and 0.5 tiles.
- **Board results** (`RESULTS_BOARD_2026-11-18.md`):
  - bit-exact against `lda_model.py` (D, logit and decision) on all 100,000 shots, 50,000 per board;
  - 95.54% on the headline mosaic against NN_live's 95.60% on the same traces (+0.063 points, p = 0.093);
  - gate loop L_50 173.62 ns on board A and 173.66 ns on board B (one load each), with the result 9 cycles after the
    last sample.
- **Latency check setting:** `lda_gate/latency_protocol_lda.py` expects the result 9 cycles after the last sample
  (`QICK_RES_MINUS_LAST`, default 9). `lda_gate/run_board_b2.sh` passes 8, build 2's count, unless `RES_MINUS_LAST=9`
  is set.
