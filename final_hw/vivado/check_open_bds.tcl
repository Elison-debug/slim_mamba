set script_dir [file dirname [file normalize [info script]]]
set projects [list [file normalize [file join $script_dir ".." "project_mamba_final_hw" "project_mamba_final_hw.xpr"]]]
foreach p $projects {
  puts "=== OPEN $p ==="
  if {![file exists $p]} { puts "MISSING: $p"; continue }
  open_project $p
  update_compile_order -fileset sources_1
  close_project
}
puts "DONE"
exit
