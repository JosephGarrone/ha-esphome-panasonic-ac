#!/usr/bin/env bash
# Linux/macOS twin of build.ps1: STLs into stl/, 3MFs into print/, PNGs into
# renders/. Headless Linux needs xvfb-run for the PNGs.
set -euo pipefail
cd "$(dirname "$0")/src"
SCAD=${OPENSCAD:-openscad}
X=""   # xvfb-run wrapper for PNGs on a headless box
run() {   # file part [extra args...]
    local f=$1 p=$2; shift 2
    rm -f "$f"
    local log; log=$($X "$SCAD" "$@" -o "$f" -D "part=\"$p\"" ac_controller_case.scad 2>&1)
    if grep -E 'WARNING|ERROR' <<<"$log"; then echo "OpenSCAD reported problems for $f" >&2; exit 1; fi
    [ -f "$f" ] || { echo "OpenSCAD did not write $f" >&2; exit 1; }
    echo "  $f"
}
mkdir -p ../stl ../renders
for p in base lid lid_in_place; do run "../stl/ac_controller_case_$p.stl" "$p" --export-format binstl; done
img() { local X=""; if [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null; then X="xvfb-run -a"; fi; run "../renders/$1.png" "$2" --preview --viewall --autocenter --imgsize=1600,1200 --colorscheme=Tomorrow "--camera=$3"; }
img ac_controller_case_exploded exploded 0,0,0,55,0,320,100
img ac_controller_case_assembly assembly 0,0,0,62,0,210,100
img ac_controller_case_lid_underside lid_under 0,0,0,35,0,30,100
python3 make_3mf.py
