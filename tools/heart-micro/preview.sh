set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
BLENDER=/opt/homebrew/bin/blender
M="$ROOT/app/public/models"
S="${1:-}"
for L in ${S:-heartwall myocyte sarcomere}; do
  AZ=-38; EL=28; FIT=0.78; EFIT=0.8
  case $L in
    heartwall) AZ=-30; EL=34;;
    myocyte) AZ=-14; EL=32; FIT=0.62; EFIT=0.62;;
    sarcomere) AZ=-25; EL=22; FIT=0.8;;
  esac
  R_GLB="$HERE/build/${L}_raw.glb" R_OUT="$HERE/previews/${L}_assembled.png" R_SAMPLES=${R_SAMPLES:-96} R_W=1800 R_H=1100 R_FIT=$FIT R_EL=$EL R_AZ=$AZ "$BLENDER" -b -P "$HERE/render.py" > /dev/null
  R_GLB="$HERE/build/${L}_raw.glb" R_MANIFEST="$M/$L.manifest.json" R_EXPLODE=1 R_OUT="$HERE/previews/${L}_exploded.png" R_SAMPLES=${R_SAMPLES:-96} R_W=1800 R_H=1100 R_FIT=$EFIT R_EL=$EL R_AZ=$AZ "$BLENDER" -b -P "$HERE/render.py" > /dev/null
done
