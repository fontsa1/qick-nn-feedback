# v1.44 campaign

v1.44 is the SoC built from QICK's project plus `vivado_scripts/v1.43/from_qick/` (same design as v1.43, a new place and
route that meets setup and hold timing at sign-off: WNS 0.000 ns, WHS +0.010 ns, 0 failing endpoints; one bus-skew
constraint is missed, see the main README). Bitstream:
`firmware_v1.44/OG_build_v1.44.bit` and `.hwh` (sha256 of the .bit starts 986c861a83be8d01); the runners read it from
`QICK_TOP` (default `firmware_v1.44`, set in `campaign_v144/env.sh`). Banner: `Nov  7 19:57:07`.

Outputs go under `campaign_v144/final/`. The latency closure check is centred on 1.4 ns for v1.44
(`final/latency/README.md`).

- `launch_v144.ps1` starts `run_all.sh` detached. Progress: `final/run_all.log`. End marker: `final/RUN_ALL_FINISHED`.
- `run_6_3.sh`, `run_drift_full.sh`, `run_board2.sh`, `run_board2_phrst.sh`, `run_loads.sh` are the stages
  `run_all.sh` runs; each can also be run alone.

## By hand: cold starts (2 per board)

Power the boards off and on, wait for them to boot, then run once per power cycle (use c2 for the second):

    bash campaign_v144/run_loads.sh campaign_v144/final/latency/cold c1

The script reloads v1.44 and calibrates on each board. `latency_protocol.py` records `board_uptime_s`, the seconds
since the board booted (read from `/proc/uptime` by the server's `board_uptime_s()`), in each load's settings, which are
printed in its `.log` and stored in its `.npz` and `.json`. A cold start reads a few minutes. A reload reads however
long the board has been up. The server must be the version that has `board_uptime_s()`: deploy it with
`board_tools/start_server.py <host> --restart`. Without it the field is `null`, as in the v1.44 cold starts in
`final/latency/cold/`, which were run before the field existed.
