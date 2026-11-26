#!/bin/sh
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT/tools/body"
python3 -I classify.py "$ROOT" > sel_report.txt
/opt/homebrew/bin/blender -b -P build_glb.py -- "$ROOT" 1100000 > build.log 2>&1
npx gltf-transform meshopt body_raw.glb "$ROOT/app/public/models/body.glb" --level medium
node bounds.mjs "$ROOT"
cd "$ROOT"
python3 -I tools/body/make_manifest.py
node tools/body/verify.mjs "$ROOT"
B=/opt/homebrew/bin/blender
$B -b -P tools/body/render.py -- "$ROOT" "$ROOT/tools/body/body_raw.glb" "$ROOT/tools/body/preview.png" 0 none 2.1 30 12 > /dev/null 2>&1
$B -b -P tools/body/render.py -- "$ROOT" "$ROOT/tools/body/body_raw.glb" "$ROOT/tools/body/preview_inner.png" 0 integumentary 2.1 25 8 > /dev/null 2>&1
$B -b -P tools/body/render.py -- "$ROOT" "$ROOT/tools/body/body_raw.glb" "$ROOT/tools/body/preview_exploded.png" 1 integumentary 3.6 35 14 > /dev/null 2>&1
