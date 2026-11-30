#!/bin/bash
# Native C++ touch effects (usermods/cube_fx/cube_touchfx.h) vs the JS twins (CubeFX.TouchFX), all five effects.
# Usage: bash cube/test/touch/run_native.sh      (needs g++ and node; exit code 1 when any max channel diff > 4)
R="$(cd "$(dirname "$0")/../../.." && pwd)"; T="$R/cube/test/touch"; W=$(mktemp -d)
g++ -std=c++17 -O2 -ffp-contract=off -I"$R/usermods/cube_fx" "$T/tfx_run.cpp" -o "$W/tfx_run" || exit 2
NODE=${NODE:-/opt/node22/bin/node}; [ -x "$NODE" ] || NODE=node
names=(glow rings lightning sparkle wave); bad=0
for fx in 0 1 2 3 4; do
  for sc in one four mid lo hi mix perf rings; do
    echo -n "== ${names[$fx]} / $sc: "; "$W/tfx_run" $fx "$T/scenarios/$sc.txt" "$W/$fx.$sc.bin" | tr '\n' ' '
    r=$($NODE "$T/parity.js" ${names[$fx]} "$T/scenarios/$sc.txt" "$W/$fx.$sc.bin" | tail -1); echo "$r"
    d=$(echo "$r" | sed -n 's/.*MAX channel diff \([0-9]*\)\/255.*/\1/p'); [ "${d:-99}" -le 4 ] || bad=1
  done
done
echo "frames kept in $W (native bins named <fx>.<scenario>.bin)"; [ $bad = 0 ] && echo "PARITY OK (max channel diff <= 4)" || echo "PARITY FAILED"; exit $bad
