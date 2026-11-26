#!/bin/sh
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
B=/opt/homebrew/bin/blender
for l in head eye brain heart; do
$B -b -P "$ROOT/tools/levels-bp3d/render.py" -- "$ROOT/tools/levels-bp3d/work/${l}_raw.glb" "$ROOT/app/public/models/$l.manifest.json" "$ROOT/tools/levels-bp3d/preview_${l}.png" 0 25 12 > /dev/null 2>&1
$B -b -P "$ROOT/tools/levels-bp3d/render.py" -- "$ROOT/tools/levels-bp3d/work/${l}_raw.glb" "$ROOT/app/public/models/$l.manifest.json" "$ROOT/tools/levels-bp3d/preview_${l}_exploded.png" 1 25 12 > /dev/null 2>&1
done
