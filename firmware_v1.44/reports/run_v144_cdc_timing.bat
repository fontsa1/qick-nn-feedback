@echo off
rem Runs v144_cdc_timing.tcl read-only on the v1.44 routed checkpoint (V144_ROUTED_DCP). Vivado runs in a scratch
rem folder under %TEMP%, where its journal and .Xil land; the reports and the log are written beside this file.
if not defined VIVADO_BIN (echo set VIVADO_BIN to the bin folder of Vivado 2023.1 & exit /b 2)
if not defined V144_ROUTED_DCP (echo set V144_ROUTED_DCP to the build's v1.43_routed.dcp & exit /b 2)
if not exist "%TEMP%144_cdc_cwd" mkdir "%TEMP%144_cdc_cwd"
cd /d "%TEMP%144_cdc_cwd"
call "%VIVADO_BIN%ivado.bat" -mode batch -log "%~dp0v144_cdc_timing.log" -nojournal -source "%~dp0v144_cdc_timing.tcl" > "%~dp0v144_cdc_timing_stdout.log" 2>&1
