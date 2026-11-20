#!/bin/bash
# Render every Heliova shot + still (auto-resume). Usage: bash blender/render_all.sh
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
R() { "$B" -b --factory-startup -P blender/heliova.py -- renders "$@" > renders/blender_out.txt 2>&1; echo "done $*"; }
# stills
[ -f renders/still_heroweb.png ]  || R still heroweb 2560 1440 96 0 x still_heroweb
[ -f renders/still_cutex.png ]    || R still cutex 2000 2400 96 0 alpha still_cutex
[ -f renders/still_cutout.png ]   || R still cutout 2000 2000 96 0 alpha still_cutout
[ -f renders/still_portrait.png ] || R still portrait 1800 2400 96 0 x still_portrait
[ -f renders/still_explode.png ]  || R still explode 2560 1440 96 1 x still_explode
[ -f renders/still_array.png ]    || R still array 2560 1440 96 0.75 x still_array
[ -f renders/still_focus.png ]    || R still focus 2560 1440 96 0.95 x still_focus
[ -f renders/still_plug.png ]     || R still plug 2560 1440 96 1 x still_plug
# sequences (1600x900, upscaled in post)
for s in explode loop reveal focus macro plug array finale; do R shot $s 1600 900 32; done
echo ALL_DONE
