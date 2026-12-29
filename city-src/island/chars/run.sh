#!/bin/bash
# Build all island characters/vehicles: waits for other Blenders + RAM gate, holds both GPU locks, fails on Traceback,
# then meshopt + quantize into island/assets/chars/ (the reference's compression; rigs and clips kept: no join/resample).
cd "$(dirname "$0")/../.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PCL="/c/Users/Kuki/Downloads/2027 Plan/control-desk/locks/gpu.lock"
GT=/c/Users/Kuki/tools/gltf-transform/node_modules/.bin/gltf-transform
while [ -n "$(powershell -NoProfile -Command "Get-Process blender -ErrorAction SilentlyContinue")" ] || [ -e "$PCL" ] || [ -d .gpu_lock ]; do sleep 20; done
bash mem_gate.sh ${GATE:-3} || { echo "FAIL mem_gate"; exit 1; }
mkdir .gpu_lock || exit 1
echo "island chars (island/chars/chars.py) (${SCRIPT:-chars.py}) started $(date '+%Y-%m-%d %H:%M')" > "$PCL"
trap 'rm -f "$PCL"; rmdir .gpu_lock' EXIT
mkdir -p final/tmp_blender final/preview_island island/assets/chars
export TEMP="$(cygpath -w "$PWD/final/tmp_blender")" TMP="$(cygpath -w "$PWD/final/tmp_blender")" PYTHONUNBUFFERED=1
"$B" -b --factory-startup -P island/chars/${SCRIPT:-chars.py} -- "$(cygpath -w "$PWD/final/preview_island")" > island/chars/log.txt 2>&1
grep -q Traceback island/chars/log.txt && { echo "FAIL $(date +%T)"; grep -B2 -A14 Traceback island/chars/log.txt | head -40; exit 1; }
grep -E "^(MADE|REPORT|FOOT|SHEET)" island/chars/log.txt
node island/chars/rootshift.mjs island/chars/raw/hero.glb || { echo "FAIL rootshift"; exit 1; }
for raw in island/chars/raw/*.glb; do
  out=island/assets/chars/$(basename "$raw")
  $GT meshopt "$raw" "$out" --level high >/dev/null 2>&1 || { echo "FAIL meshopt $raw"; exit 1; }
  echo "$(basename "$raw") $(stat -c %s "$raw") -> $(stat -c %s "$out")"
done
echo "DONE $(date +%T)"
