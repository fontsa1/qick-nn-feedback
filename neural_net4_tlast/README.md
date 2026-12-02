# NN_axi 1.41 (HLS)

The buffer-readback classifier, derived from the `NN_axi.cpp` wrapper of [16]'s code: it reads the readout buffer's
readback after each shot (windows delimited by TLAST), runs the network and writes its result to BRAM, where the host
reads it. Built into v1.44 as the packaged core `NN_axi_prj/solution1/impl/ip/xilinx_com_hls_NN_axi_1_41.zip`, which
`vivado_scripts/v1.43/from_qick/nnqick_from_qick.tcl` installs.

- `firmware/NN_axi.cpp`, `NN_axi.h`: the wrapper (signed sample reading, TLAST restart, capture mode, a ring buffer of
  results, counters).
- `firmware/NN.cpp`, `NN.h`, `defines.h`, `parameters.h`, `weights/`: hls4ml 1.3.0 output for
  `models/model_v140_200k_seed20260904.h5`, unedited.
- hls4ml config: the conversion used `make_hls_config()` in
  `analysis_scripts/acquisition/export_signed_domain_model.py`, the same function as NN_live's. The generated types in
  `defines.h` equal those of `neural_net4_live576s/` except the logit type, which wraps here (hls4ml's default) and
  saturates in NN_live; `neural_net4_live576s/hls4ml_config_w576_box.yml` shows the resulting per-layer precisions.
- `NN_axi_test.cpp`, `tb_data/`: the C testbench.
- `project.tcl`, `csim_tlast.tcl`, `csynth_tlast.tcl`, `export_tlast.tcl`: run with `vitis_hls -f <script>` in this
  folder, in that order.
