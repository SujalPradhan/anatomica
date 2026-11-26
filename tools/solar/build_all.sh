set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
"$BLENDER" -b -P "$HERE/build_solar.py" | grep -E "EXPORTED|Error|Traceback"
python3 "$HERE/make_manifest.py"
python3 "$HERE/verify.py" "$M/solar.glb" "$M/solar.manifest.json"
bash "$HERE/previews.sh"
