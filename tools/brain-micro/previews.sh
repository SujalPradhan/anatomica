HERE="$(cd "$(dirname "$0")" && pwd)"
S="${SAMPLES:-64}"
bash "$HERE/prev.sh" cortex $S 0.72 22 -32 1800 1100
bash "$HERE/prev.sh" neuron $S 0.7 20 -25 1800 900
bash "$HERE/prev.sh" synapse $S 0.74 14 -30 1500 1100
echo done > "$HERE/.previews.done"
