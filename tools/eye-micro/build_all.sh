set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
mkdir -p "$HERE/build"
[ -d "$HERE/node_modules" ] || (cd "$HERE" && npm install --silent)
for S in rod retina; do
  "$BLENDER" -b -P "$HERE/build_$S.py" > "$HERE/build/$S.log" 2>&1
  "$HERE/node_modules/.bin/gltf-transform" meshopt "$HERE/build/${S}_raw.glb" "$M/$S.glb" --level medium > /dev/null
  python3 "$HERE/verify.py" $S
done
if [ -z "$SKIP_PREVIEW" ]; then
  for S in rod retina; do
    if [ $S = rod ]; then DIM="R_W=1000 R_H=1400 R_FIT=1.0"; else DIM="R_W=1800 R_H=1100 R_FIT=0.8"; fi
    env $DIM R_GLB="$HERE/build/${S}_raw.glb" R_OUT="$HERE/preview_$S.png" R_SAMPLES=${R_SAMPLES:-96} R_EL=${EL:-14} R_AZ=-24 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
    env $DIM R_GLB="$HERE/build/${S}_raw.glb" R_MANIFEST="$M/$S.manifest.json" R_EXPLODE=1 R_OUT="$HERE/preview_${S}_exploded.png" R_SAMPLES=${R_SAMPLES:-96} R_EL=${EL:-14} R_AZ=-24 "$BLENDER" -b -P "$HERE/render.py" > /dev/null
  done
fi
