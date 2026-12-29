#!/bin/bash
# *_raw.glb -> *.glb the reference's way: palette, meshopt + quantize (no Draco, no image textures). One glb per island + island.glb (all four).
cd "$(dirname "$0")/assets" || exit 1
GT=/c/Users/Kuki/tools/gltf-transform/node_modules/.bin/gltf-transform
for raw in isl_*_raw.glb island_raw.glb; do
  out=${raw%_raw.glb}.glb
  node ../fixcolor.mjs "$raw" _c.glb >/dev/null || { echo "FAIL fixcolor $raw"; exit 1; }
  $GT palette _c.glb _p.glb >/dev/null 2>&1 || cp _c.glb _p.glb
  $GT meshopt _p.glb "$out" --level high >/dev/null 2>&1 || { echo "FAIL meshopt $raw"; exit 1; }
  rm -f _p.glb _c.glb; echo "$out $(stat -c %s "$raw") -> $(stat -c %s "$out")"
done
