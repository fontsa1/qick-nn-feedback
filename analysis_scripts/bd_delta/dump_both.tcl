# Dumps two block designs with dump_bd: QICK's qick_tprocv2_4x2_standard (commit 779dffa, rebuilt in this script's
# folder from proj.tcl) and our v1.43 project (opened read-only). Set QICK_SRC to a QICK checkout at commit 779dffa and
# QICK_V143_DIR to the v1.43 Vivado project folder. Keep this folder's path short on Windows (260-character limit).
foreach v {QICK_SRC QICK_V143_DIR} { if {![info exists ::env($v)]} { error "set $v" } }
set QICK_PROJ $::env(QICK_SRC)/firmware/projects/qick_tprocv2_4x2_standard
set OUR_XPR $::env(QICK_V143_DIR)/top.xpr
set here [file dirname [file normalize [info script]]]
source $here/dump_bd.tcl
set_param general.maxThreads 2
set ::origin_dir_loc $QICK_PROJ
cd $here
if {[catch {source $::origin_dir_loc/proj.tcl} e]} { puts "proj.tcl stopped (expected at the wrapper add): $e" }
open_bd_design [get_files d_1.bd]
dump_bd $here/qick_779dffa_d_1.tsv
puts "VANILLA_DUMPED"
close_project
open_project -read_only $OUR_XPR
open_bd_design [get_files OG_build.bd]
dump_bd $here/v143_OG_build.tsv
puts "OURS_DUMPED"
close_project
puts "DUMP_DONE"
