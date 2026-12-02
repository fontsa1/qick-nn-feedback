# RTL and constraint read by the build

`vivado_scripts/v1.43/from_qick/nnqick_from_qick.tcl` and the variant builds read our RTL and the CDC constraint from
here. `rtl/` at the repository root holds byte-identical copies of the files the build uses.

- `rtl/`: `boxcar_tap.v` (low-latency decimation), `dac_gate.v` (pulse gate on the DAC stream), `live_res_cdc.v`
  (decision clock crossing), `trig_sync.v` (classify-trigger synchronizer), `seg_stamp.v` and `rf_tap.v` (timestamps
  and taps for the latency measurement), `live_rec_wreg.v`. `live_res_axis.v` is not used by the build.
- `constraints/live_res_cdc.xdc`: the CDC constraint of the build. `live_res_cdc_optionB.xdc` and
  `live_res_cdc_toplevel.xdc` are unused variants; their headers say when each would apply.
