#!/bin/sh
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
T="$ROOT/tools/levels-bp3d"
cd "$T"
[ -d node_modules ] || npm install --silent
mkdir -p work
for l in head eye brain heart; do
/opt/homebrew/bin/blender -b -P build_glb.py -- "$ROOT" $l > work/$l.log 2>&1
npx gltf-transform meshopt work/${l}_raw.glb "$ROOT/app/public/models/$l.glb" --level medium
done
python3 -I make_manifest.py "$ROOT"
python3 -I edit_body_manifest.py "$ROOT"
node verify.mjs "$ROOT"
sh previews.sh
