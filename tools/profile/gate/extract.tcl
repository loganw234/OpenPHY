# Magic script: extract one standard cell's layout with its parasitics into a SPICE subcircuit.
#   magic -dnull -noconsole -T TECH -rcfile RCFILE extract.tcl   with the variables CELL_DIR, CELL and OUTDIR in the environment.
# Part of the gate's experiment on whether a schematic chain can be held to a table characterised with parasitics;
# not part of the verdict.
set cell_dir $::env(CELL_DIR)
set cell $::env(CELL)
set outdir $::env(OUTDIR)
file mkdir $outdir
cd $outdir
addpath $cell_dir
load $cell
select top cell
extract all
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice format ngspice
ext2spice subcircuit top on
ext2spice -o $outdir/$cell.pex.spice
quit -noprompt
