#!/bin/bash
# Rebuilds the touch scripts, runs them on the desktop VM harness and compares with the JS twins in cube/js/cube_fx.js.
# Usage (from anywhere):  bash cube/test/touch/run_all.sh
set -e
R="$(cd "$(dirname "$0")/../../.." && pwd)"; T="$R/cube/test/touch"; W=$(mktemp -d)
python3 "$T/build_touch.py"                                   # .src strings -> cube/scripts/touch_*.cvs/.cvm
# patched copy of cube_vm.h that records the max ops per section (cvmMaxOps); the original is not touched
mkdir -p "$W/inc"; python3 - "$R/usermods/cube_fx/cube_vm.h" "$W/inc/cube_vm.h" <<'PY'
import sys
s = open(sys.argv[1]).read()
s = s.replace("namespace cvm {\n\n// ============================== SPEC", "#define CVM_COUNT_OPS 1\ninline unsigned cvmMaxOps[2] = {0, 0};\nnamespace cvm {\n\n// ============================== SPEC", 1)
s = s.replace("done:\n  if (out)", "done:\n  if (ops > cvmMaxOps[isPixel ? 1 : 0]) cvmMaxOps[isPixel ? 1 : 0] = ops;\n  if (out)", 1)
open(sys.argv[2], 'w').write(s)
PY
g++ -std=c++17 -O2 -I"$W/inc" -I"$R/usermods/cube_fx" "$T/touch_run.cpp" -o "$W/touch_run"
NODE=${NODE:-/opt/node22/bin/node}; [ -x "$NODE" ] || NODE=node
# 1) native C++ vs JS twins (the real parity test)
bash "$T/run_native.sh" || echo "NATIVE PARITY FAILED"
# 2) look reference: the scripts (max 4 touches, 1 and 4 touch scenarios) vs the JS twins at the same knobs
for fx in lightning sparkle wave; do
  for sc in one four mid lo hi mix; do
    echo "== script $fx / $sc"; "$W/touch_run" "$R/cube/scripts/touch_$fx.cvm" "$T/scenarios/$sc.txt" "$W/$fx.$sc.bin" | grep -v "^cube/scripts"
    $NODE "$T/parity.js" $fx "$T/scenarios/$sc.txt" "$W/$fx.$sc.bin" | tail -1
  done
done
echo "== script rings (touch.cvm) vs JS rings at knobs 0.5 (script has no knobs; expect small differences: speed 4.01 vs 4, 1 ring)"
"$W/touch_run" "$R/cube/scripts/touch.cvm" "$T/scenarios/rings.txt" "$W/rings.bin" | grep -v "^cube/scripts"
$NODE "$T/parity.js" rings "$T/scenarios/rings.txt" "$W/rings.bin" | tail -1
python3 "$T/maxops.py" "$R/cube/scripts/touch_lightning.cvs"; python3 "$T/maxops.py" "$R/cube/scripts/touch_sparkle.cvs"; python3 "$T/maxops.py" "$R/cube/scripts/touch_wave.cvs"
echo "(frames kept in $W; render one with: python3 $T/render.py $W/lightning.mid.bin out.png)"
