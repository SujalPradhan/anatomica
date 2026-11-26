set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
B=/opt/homebrew/bin/blender
S="$1"; SAMP="${2:-96}"; FIT="${3:-0.72}"; EL="${4:-22}"; AZ="${5:--32}"; W="${6:-1800}"; H="${7:-1100}"; WHICH="${8:-both}"
M="$ROOT/app/public/models"
if [ "$WHICH" != "exp" ]; then
R_GLB="$HERE/raw/$S.glb" R_AZ=$AZ R_OUT="$HERE/preview_$S.png" R_SAMPLES=$SAMP R_W=$W R_H=$H R_FIT=$FIT R_EL=$EL $B -b -P "$HERE/render.py" > /dev/null 2>&1
fi
if [ "$WHICH" != "asm" ]; then
R_GLB="$HERE/raw/$S.glb" R_AZ=$AZ R_MANIFEST="$M/$S.manifest.json" R_EXPLODE=1 R_OUT="$HERE/preview_${S}_exploded.png" R_SAMPLES=$SAMP R_W=$W R_H=$H R_FIT=$(python3 -c "print($FIT+0.08)") R_EL=$EL $B -b -P "$HERE/render.py" > /dev/null 2>&1
fi
