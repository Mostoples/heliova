#!/bin/bash
# Heliova v2 (parabolic trough) — all shots + stills, auto-resume. bash blender/render_v2.sh
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
R() { "$B" -b --factory-startup -P blender/trough.py -- renders/v2 "$@" > renders/v2_out.txt 2>&1; echo "done $*"; }
for s in logo_in dawn glide tube track explode plug field hero logo_out loop; do R shot $s 1600 900 28; done
[ -f renders/v2/still_hero.png ]     || R still concept_hero 2560 1440 96 0 x still_hero
[ -f renders/v2/still_portrait.png ] || R still portrait 1800 2400 96 0 x still_portrait
[ -f renders/v2/still_explode.png ]  || R still explode 2560 1440 96 1 x still_explode
[ -f renders/v2/still_field.png ]    || R still field 2560 1440 96 0.45 x still_field
[ -f renders/v2/still_plug.png ]     || R still plug 2560 1440 96 1 x still_plug
[ -f renders/v2/still_tube.png ]     || R still tube 2560 1440 96 0.8 x still_tube
[ -f renders/v2/still_track.png ]    || R still track 2560 1440 96 0.6 x still_track
[ -f renders/v2/still_cutout.png ]   || R still cutout 2200 1500 96 0 alpha still_cutout
[ -f renders/v2/still_cutex.png ]    || R still cutex 2200 1700 96 0 alpha still_cutex
"$B" -b --factory-startup -P blender/trough.py -- web/assets/model glb > renders/v2_glb.txt 2>&1
echo ALL_DONE
