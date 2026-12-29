#!/bin/bash
# One island bake: waits for other Blenders + the RAM gate, holds both locks, fails on any Traceback.
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PCL="/c/Users/Kuki/Downloads/2027 Plan/control-desk/locks/gpu.lock"
# wait for a free GPU + RAM, then take the lock; if another job grabbed it meanwhile, wait again
while :; do
  while [ -n "$(powershell -NoProfile -Command "Get-Process blender -ErrorAction SilentlyContinue")" ] || [ -e "$PCL" ] || [ -d .gpu_lock ]; do sleep 20; done
  bash mem_gate.sh ${GATE:-6} || { echo "FAIL mem_gate"; exit 1; }
  [ -e "$PCL" ] || [ -d .gpu_lock ] || { mkdir .gpu_lock 2>/dev/null && break; }
done
echo "island bake (island/island.py) started $(date '+%Y-%m-%d %H:%M')" > "$PCL"
trap 'rm -f "$PCL"; rmdir .gpu_lock' EXIT
mkdir -p final/tmp_blender
export TEMP="$(cygpath -w "$PWD/final/tmp_blender")" TMP="$(cygpath -w "$PWD/final/tmp_blender")" PYTHONUNBUFFERED=1
"$B" -b --factory-startup -P island/island.py > island/bake_log.txt 2>&1
grep -q Traceback island/bake_log.txt && { echo "FAIL $(date +%T)"; grep -A12 Traceback island/bake_log.txt | head -30; exit 1; }
grep ISL island/bake_log.txt | tail -20; echo "DONE $(date +%T)"
