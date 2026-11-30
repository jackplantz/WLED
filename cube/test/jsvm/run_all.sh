#!/bin/bash
# Parity: C++ cube_vm.h (desktop) vs cube/js/cube_vm.js for every cube/scripts/*.cvm, 4 scenarios x 120 frames
# (knobs, options, touches, audio/mods, palette path). Passes when the max channel difference is <= 2/255.
# Usage: bash cube/test/jsvm/run_all.sh
R="$(cd "$(dirname "$0")/../../.." && pwd)"; T="$R/cube/test/jsvm"; W=$(mktemp -d)
NODE=${NODE:-/opt/node22/bin/node}; [ -x "$NODE" ] || NODE=node
g++ -O2 -std=c++17 -I "$R/usermods/cube_fx" -o "$W/dump" "$T/dump_frames.cpp" || exit 1
fail=0
for f in "$R"/cube/scripts/*.cvm; do
  for s in 0 1 2 3; do
    "$W/dump" "$f" $s "$W/o.bin" || { echo "$(basename "$f") s$s: C++ run failed"; fail=1; continue; }
    $NODE "$T/compare.js" "$f" $s "$W/o.bin" || fail=1
  done
done
rm -rf "$W"
[ $fail = 0 ] && echo "ALL PARITY OK" || echo "PARITY FAILURES"
exit $fail
