HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
M="$ROOT/app/public/models"
T="$(mktemp -d)"
python3 - "$M/earth.manifest.json" "$T/broken.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
m['parts'][0]['mesh'] = 'inner-core-typo'
m['parts'][3]['group'] = 'no-such-group'
m['parts'][5]['center'][1] += 0.5
m['parts'].append(dict(m['parts'][7]))
json.dump(m, open(sys.argv[2], 'w'))
PY
python3 "$HERE/verify.py" "$M/earth.glb" "$T/broken.json"
echo "exit code $?"
