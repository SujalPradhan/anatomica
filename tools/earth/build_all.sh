set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
"$BLENDER" -b -P "$HERE/build_earth.py"
python3 "$HERE/make_manifest.py"
python3 "$HERE/verify.py" "$M/earth.glb" "$M/earth.manifest.json"
R_ENGINE=CYCLES R_GLB="$M/earth.glb" R_OUT="$HERE/preview.png" R_SAMPLES=96 R_W=1800 R_H=1100 R_FIT=0.66 R_VIEW=1,0.5,0.55 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
R_ENGINE=CYCLES R_GLB="$M/earth.glb" R_MANIFEST="$M/earth.manifest.json" R_EXPLODE=1 R_OUT="$HERE/preview_exploded.png" R_SAMPLES=96 R_W=1800 R_H=1100 R_FIT=0.62 R_VIEW=0.55,0.26,1 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
