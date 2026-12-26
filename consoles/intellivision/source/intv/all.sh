#!/bin/bash
# all.sh OUT.rom : from the Dreamcast version's own source to the game (about 2 minutes). Needs gcc, python3 with numpy and PIL
set -e; D="$(cd "$(dirname "$0")" && pwd)"; O="$(realpath -m "$1")"; bash "$D/../render/b.sh"; cd "$D"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; python3 film.py; python3 pack.py "$O"
