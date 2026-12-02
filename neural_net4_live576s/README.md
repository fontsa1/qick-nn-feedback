# NN_live 1.5 (HLS)

The streaming classifier: it accumulates the first layer of the deployed network (576-sample window, N → 4 → 1, ternary)
as the readout's decimated samples arrive, and writes its decision to the result ring and to its output port, which
reaches `dac_gate` through `live_res_cdc`. Built into v1.44 as the packaged core
`NN_live_prj/solution1/impl/ip/xilinx_com_hls_NN_live_1_5.zip`, which
`vivado_scripts/v1.43/from_qick/nnqick_from_qick.tcl` installs.

- `firmware/NN_live.cpp`, `NN_live.h`: the streaming wrapper and its BRAM record layout.
- `firmware/NN.cpp`, `NN.h`, `defines.h`, `parameters.h`, `weights/`: hls4ml 1.3.0 output for
  `models/model_signed_domain_seed20260901_w576_box.h5` (one edit, `defines.h` line 33; see `NOTICE`).
- `hls4ml_config_w576_box.yml`: the hls4ml config of that conversion, as written by `make_hls_config()` in
  `analysis_scripts/acquisition/export_signed_domain_model.py`.
- `gen_live_rom.py`: packs the first-layer weights into `firmware/NN_live_rom.h`, one 16-bit word per sample.
- `NN_live_test.cpp`, `tb_ref_nn.cpp`, `make_tb_data.py`, `tb_data/`: the C testbench, which compares every shot with
  hls4ml's own `NN()`.
- `project.tcl`, `csim_live.tcl`, `csynth_live.tcl`, `export_live.tcl`: run with `vitis_hls -f <script>` in this folder,
  in that order; their logs are the `*_v1.5.log` files.
