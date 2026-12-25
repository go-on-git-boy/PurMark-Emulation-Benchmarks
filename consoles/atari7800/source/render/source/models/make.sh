#!/bin/bash
# make.sh : builds ../models.h again. Needs node, "npm i three" in this folder, and python3. build.sh does not need it, models.h is included
cd "$(dirname "$0")"; node export.mjs models.json >/dev/null && python3 lists.py ../models.h models.json car0=vehicle-truck-red.glb car1=vehicle-truck-yellow.glb car2=vehicle-truck-green.glb far0=vehicle-truck-red.glb:.3 far1=vehicle-truck-yellow.glb:.3 far2=vehicle-truck-green.glb:.3
