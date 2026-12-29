#!/bin/bash
# Queue an rt export (+ bake) behind any running Blender: one Blender at a time, both locks held, released on exit.
#   bash rt/run_export.sh "<task label>" <rt_export arg|bake-only>
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PCL="/c/Users/Kuki/Downloads/2027 Plan/control-desk/locks/gpu.lock"
LABEL="$1"; ARG="$2"
while :; do   # one Blender at a time, then the lead's RAM gate (6 GB free); re-check the locks after the gate
  while tasklist | grep -qi blender || [ -e "$PCL" ] || [ -d .gpu_lock ]; do sleep 30; done
  bash mem_gate.sh 6 || continue
  tasklist | grep -qi blender || [ -e "$PCL" ] || [ -d .gpu_lock ] || break
done
mkdir .gpu_lock || exit 1
echo "$LABEL started $(date '+%Y-%m-%d %H:%M')" > "$PCL"
trap 'rm -f "$PCL"; rmdir .gpu_lock' EXIT
export TEMP="$(cygpath -w "$PWD/final/tmp_blender")" TMP="$(cygpath -w "$PWD/final/tmp_blender")" PYTHONUNBUFFERED=1
echo "START $(date +%T) $ARG"
if [ "$ARG" != "bake-only" ]; then
  RT_OUT=rt/assets/src "$B" -b --factory-startup -P rt/rt_export.py -- $ARG > rt/export_r4_log.txt 2>&1
  grep -q Traceback rt/export_r4_log.txt && { echo "FAIL export $(date +%T)"; exit 1; }
fi
"$B" -b --factory-startup -P rt/rt_bake.py > rt/bake_r4_log.txt 2>&1
grep -q Traceback rt/bake_r4_log.txt && { echo "FAIL bake $(date +%T)"; exit 1; }
echo "DONE $(date +%T)"
