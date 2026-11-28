#!/usr/bin/env bash
# Captures every scene (4 at a time), then encodes each into an 8 s loop and a poster.
# usage: render-all.sh <outDir> [scene ...]
set -euo pipefail
cd "$(dirname "$0")"
OUT="$1"; shift
FF=/c/Users/Kuki/anaconda3/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win64-v4.2.2.exe
scenes=("$@")
[ ${#scenes[@]} -eq 0 ] && scenes=(relexRollout relexHypercare relexExceptions relexAi relexWaste relexSku officeSupply pmApp claimApp mcpAgent complexApp erpSync)
mkdir -p "$OUT"
printf '%s\n' "${scenes[@]}" | xargs -P 4 -I{} node capture.mjs {} frames/{} 8 30
for sc in "${scenes[@]}"; do
  "$FF" -hide_banner -loglevel error -y -framerate 30 -i "frames/$sc/%04d.jpg" \
    -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart -an "$OUT/$sc.mp4"
  # The poster is the moment the card is complete, not the empty first frame.
  "$FF" -hide_banner -loglevel error -y -i "frames/$sc/0165.jpg" -vf scale=720:-1 -c:v libwebp -quality 55 "$OUT/$sc-poster.webp"
  echo "$sc $(stat -c %s "$OUT/$sc.mp4")"
done
