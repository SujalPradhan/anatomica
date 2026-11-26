set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
"$BLENDER" -b -P "$HERE/build_cell.py"
python3 "$HERE/verify.py" "$M/cell.glb" "$M/cell.manifest.json"
R_GLB="$M/cell.glb" R_OUT="$HERE/preview.png" R_SAMPLES=128 R_W=1800 R_H=1100 R_FIT=0.74 R_EL=26 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
R_GLB="$M/cell.glb" R_MANIFEST="$M/cell.manifest.json" R_EXPLODE=1 R_OUT="$HERE/preview_exploded.png" R_SAMPLES=128 R_W=1800 R_H=1100 R_FIT=0.8 R_EL=24 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
