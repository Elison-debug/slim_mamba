set script_dir [file dirname [file normalize [info script]]]
set root_dir [file normalize [file join $script_dir ".."]]
set xpr [file join $root_dir "project_mamba_final_hw" "project_mamba_final_hw.xpr"]
open_project $xpr
set ips [glob -nocomplain [file join $root_dir "ip" "*" "*.xci"]]
foreach ip $ips {
  if {[llength [get_files -quiet $ip]] == 0} { add_files -norecurse $ip }
}
update_compile_order -fileset sources_1
generate_target all [get_files $ips]
export_ip_user_files -of_objects [get_files $ips] -no_script -sync -force -quiet
close_project
exit
