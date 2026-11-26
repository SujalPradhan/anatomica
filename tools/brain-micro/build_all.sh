set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
cd "$HERE"
[ -d node_modules ] || npm install --silent
for s in cortex neuron synapse; do
  "$BLENDER" -b -P "$HERE/build_$s.py" 2>&1 | grep -E "EXPORTED|Error|Traceback" || true
done
bash "$HERE/pack.sh" cortex neuron synapse
node "$HERE/verify.mjs"
node "$HERE/verify.mjs" --selftest
bash "$HERE/previews.sh"
