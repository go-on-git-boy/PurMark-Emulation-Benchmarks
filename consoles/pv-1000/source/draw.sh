#!/bin/bash
# draw.sh : makes squares.pkl again. RENDER: the folder consoles/sg1000/source with the drawing tool made
set -e; cd "$(dirname "$0")"; export RENDER=$(realpath "${RENDER:-../../sg1000/source}")
python3 pics.py & python3 comp.py & wait
python3 data.py
