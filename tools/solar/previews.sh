set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
M="$ROOT/app/public/models"
B=/opt/homebrew/bin/blender
S="${R_SAMPLES:-96}"
W="${R_W:-1800}"
Hh="${R_H:-1100}"
if [ "$1" != "x" ]; then
R_GLB="$M/solar.glb" R_OUT="$HERE/preview.png" R_SAMPLES=$S R_W=$W R_H=$Hh R_FIT="${A_FIT:-0.5}" R_CAM="${A_CAM:-0.15,0.7,1.0}" "$B" -b -P "$HERE/render.py" | grep -E "RENDERED|Error|Traceback" || true
fi
if [ "$1" != "a" ]; then
R_GLB="$M/solar.glb" R_MANIFEST="$M/solar.manifest.json" R_EXPLODE=1 R_OUT="$HERE/preview_exploded.png" R_SAMPLES=$S R_W=$W R_H=$Hh R_FIT="${X_FIT:-0.7}" R_CAM="${X_CAM:-0.0,0.62,1.0}" R_TARGET="${X_TGT:--0.1,0.55,-0.3}" "$B" -b -P "$HERE/render.py" | grep -E "RENDERED|Error|Traceback" || true
fi
