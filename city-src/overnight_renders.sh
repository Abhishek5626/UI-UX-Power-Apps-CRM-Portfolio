#!/usr/bin/env bash
# Overnight GPU batch (27 -> 28 Dec): final-quality stills from the existing scripts, no new code.
# Each step is independent; a failed step is logged and the batch moves on.
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
D="C:/Users/Kuki/Downloads/portfolio-studio/city-src"
O="$D/final"; mkdir -p "$O/logs"
PL="my_studio,starbucks,nike,my_work,mcdonalds,travel,say_hello"
run() { name=$1; shift; echo "$(date '+%H:%M') start $name" >> "$O/logs/batch.log"
  "$B" -b -P "$@" > "$O/logs/$name.log" 2>&1 && st=ok || st=FAIL
  echo "$(date '+%H:%M') $st $name" >> "$O/logs/batch.log"; }
cd "$D"
# 1 whole city, 4K
run city_overview_4k city.py -- "$O/city_overview_4k.png" 512 overview --places $PL --size 3840x2160
# 2 every placed place in its city setting
for k in my_studio starbucks nike my_work mcdonalds travel say_hello; do
  run city_$k city.py -- "$O/city_$k.png" 256 $k --places $PL --size 2400x1800
done
# 3 street-life views
for k in street life arrival; do run city_$k city.py -- "$O/city_$k.png" 256 $k --places $PL --size 2400x1800; done
# 4 portfolio-quality hero stills of the user's own buildings (audit look)
for s in studio:diorama_studio travel:diorama_travel work:diorama_work hello:diorama_hello; do
  run diorama_${s%%:*} "elements/${s##*:}.py" -- "$O/diorama_${s%%:*}_2k.png" 512 2000
done
echo "$(date '+%H:%M') BATCH DONE" >> "$O/logs/batch.log"
