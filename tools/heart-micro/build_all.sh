set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
cd "$HERE"
[ -d node_modules ] || npm install --no-audit --no-fund
mkdir -p build previews
for L in heartwall myocyte sarcomere; do
  "$BLENDER" -b -P "$HERE/build_$L.py" > "$HERE/build/$L.log" 2>&1
  npx gltf-transform meshopt "$HERE/build/${L}_raw.glb" "$M/$L.glb" --level medium
done
node "$HERE/verify.mjs" "$ROOT"
if [ "${SKIP_PREVIEW:-0}" != "1" ]; then
  "$HERE/preview.sh"
fi
