set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
cd "$HERE"
for s in "$@"; do
  npx gltf-transform meshopt "raw/$s.glb" "$ROOT/app/public/models/$s.glb" --level medium > /dev/null
  ls -la "$ROOT/app/public/models/$s.glb"
done
