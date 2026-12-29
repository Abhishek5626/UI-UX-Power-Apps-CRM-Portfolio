#!/bin/bash
# Shrink rt/assets/*.glb in place with glTF-Transform; originals go to assets/orig/ (re-run after every export/bake).
# Draco at encode/decode speed 0 (best ratio: -11% vs default). Static meshes: Draco re-encode at 12-bit positions / 8-bit normals + colours (1 cm on a 40 m tile; colours already on 1/12 AO plateaus).
# Rigs (hero, dog): Draco on the mesh only (14-bit positions), skins + clips untouched (no optimize: it resamples and joins).
cd "$(dirname "$0")/assets" || exit 1
GT=/c/Users/Kuki/tools/gltf-transform/node_modules/.bin/gltf-transform
mkdir -p orig
for f in *.glb; do
  [ "$(stat -c %s "$f")" = "$(cat "orig/$f.shrunk" 2>/dev/null)" ] || cp "$f" "orig/$f"   # not our own output: a new export, keep it as the original
  case "$f" in
    hero.glb|dog.glb) $GT draco "orig/$f" "$f" --quantize-position 14 --quantize-normal 10 --quantize-color 8 --encode-speed 0 --decode-speed 0 >/dev/null 2>&1 ;;
    scooter.glb) ;;
    *) $GT draco "orig/$f" "$f" --quantize-position 12 --quantize-normal 8 --quantize-color 8 --encode-speed 0 --decode-speed 0 >/dev/null 2>&1 ;;
  esac
  stat -c %s "$f" > "orig/$f.shrunk"
  echo "$f $(stat -c %s "orig/$f") -> $(stat -c %s "$f")"
done
echo "total $(cat *.glb | wc -c)"
