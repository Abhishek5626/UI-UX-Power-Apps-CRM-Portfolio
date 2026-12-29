#!/bin/bash
# island_raw.glb -> island.glb the reference's way: palette (one material), meshopt + quantize (no Draco, no image textures).
cd "$(dirname "$0")/assets" || exit 1
GT=/c/Users/Kuki/tools/gltf-transform/node_modules/.bin/gltf-transform
$GT palette island_raw.glb _p.glb >/dev/null 2>&1 || cp island_raw.glb _p.glb
$GT meshopt _p.glb island.glb --level high >/dev/null 2>&1 || { echo FAIL meshopt; exit 1; }
rm -f _p.glb; echo "island.glb $(stat -c %s island_raw.glb) -> $(stat -c %s island.glb)"
