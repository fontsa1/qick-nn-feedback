# First NN_live (770-sample window)

The first streaming classifier, on the full 770-sample window. The v1.44 build uses one file from here,
`rtl/live_window_gate.v` (the window gate in front of NN_live; `rtl/` at the repository root holds a byte-identical
copy). The rest documents the design NN_live 1.5 (`neural_net4_live576s/`) grew from, with the same record layout:

- `firmware/NN_live.h`: the BRAM record layout, which the host scripts cite; `NN_live_rom.h` and `gen_live_rom.py`:
  the first-layer weight ROM for the 770-sample network (`firmware/weights/w2.txt`, hls4ml output).
- `rtl/live_res_axis.v`: not used by the build.
