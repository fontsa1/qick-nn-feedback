@echo off
rem Runs v144_cdc_timing.tcl read-only on the v1.44 routed checkpoint. cwd = vivado_cwd (journal/.Xil land there).
if not defined VIVADO_BIN (echo set VIVADO_BIN to the bin folder of Vivado 2023.1 & exit /b 2)
cd /d %~dp0..\vivado_cwd
call "%VIVADO_BIN%\vivado.bat" -mode batch -log ..\logs\v144_cdc_timing.log -journal ..\logs\v144_cdc_timing.jou -source ..\tcl\v144_cdc_timing.tcl > ..\logs\v144_cdc_timing_stdout.log 2>&1
