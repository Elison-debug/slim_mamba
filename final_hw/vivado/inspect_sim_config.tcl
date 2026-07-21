set script_dir [file dirname [file normalize [info script]]]
set xpr [file normalize [file join $script_dir ".." "project_mamba_final_hw" "project_mamba_final_hw.xpr"]]
open_project $xpr
