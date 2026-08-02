#!/usr/bin/env bash
# Rebuild Ken-Burns dive + connector clips from assets/stills/*.jpg
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STILLS="$ROOT/assets/stills"
VID="$ROOT/assets/vid"
FRAMES="$ROOT/assets/frames"
mkdir -p "$VID" "$FRAMES"

declare -A FILE=(
  [edge]=world-scene-edge.jpg
  [datacenter]=world-scene-datacenter.jpg
  [encrypt]=world-scene-encrypt.jpg
  [agents]=world-scene-agents.jpg
  [lake]=world-scene-lake.jpg
  [frameworks]=world-scene-frameworks.jpg
  [trust]=world-scene-trust.jpg
)
IDS=(edge datacenter encrypt agents lake frameworks trust)

for id in "${IDS[@]}"; do
  src="$STILLS/${FILE[$id]}"
  echo "dive $id"
  ffmpeg -y -loop 1 -i "$src" \
    -vf "zoompan=z='1.05+0.55*(on/119)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)-ih*0.02*(on/119)':d=120:s=960:540:fps=30,unsharp=5:5:0.5" \
    -t 4 -an -c:v libx264 -preset veryfast -crf 28 -pix_fmt yuv420p -g 6 -movflags +faststart \
    "$VID/${id}-dive.mp4"
  ffmpeg -y -sseof -0.05 -i "$VID/${id}-dive.mp4" -frames:v 1 "$FRAMES/${id}-end.jpg"
  ffmpeg -y -ss 0 -i "$VID/${id}-dive.mp4" -frames:v 1 "$FRAMES/${id}-start.jpg"
done

for i in 0 1 2 3 4 5; do
  a=${IDS[$i]}
  b=${IDS[$((i+1))]}
  echo "conn $a -> $b"
  ffmpeg -y \
    -loop 1 -t 2.4 -i "$FRAMES/${a}-end.jpg" \
    -loop 1 -t 2.4 -i "$FRAMES/${b}-start.jpg" \
    -filter_complex "[0:v]scale=960:540,setsar=1,format=yuv420p[v0];[1:v]scale=960:540,setsar=1,format=yuv420p[v1];[v0][v1]xfade=transition=fade:duration=0.8:offset=1.4,format=yuv420p" \
    -an -c:v libx264 -preset veryfast -crf 28 -pix_fmt yuv420p -g 6 -movflags +faststart \
    "$VID/conn-${a}-to-${b}.mp4"
done

echo "done → $VID"
