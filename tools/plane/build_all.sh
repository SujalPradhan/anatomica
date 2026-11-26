set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
"$BLENDER" -b -P "$HERE/build_plane.py"
python3 "$HERE/make_manifest.py"
python3 "$HERE/verify.py" "$M/plane.glb" "$M/plane.manifest.json"
R_ENGINE=CYCLES R_GLB="$M/plane.glb" R_OUT="$HERE/preview.png" R_SAMPLES=96 R_W=1800 R_H=1100 R_FIT=0.47 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
R_ENGINE=CYCLES R_GLB="$M/plane.glb" R_MANIFEST="$M/plane.manifest.json" R_EXPLODE=1 R_OUT="$HERE/preview_exploded.png" R_SAMPLES=96 R_W=1800 R_H=1100 R_FIT=0.7 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
