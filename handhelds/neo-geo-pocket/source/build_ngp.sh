#!/bin/bash
# build_ngp.sh OUT.ngp [-DPART=n] : the grey Neo Geo Pocket. The same as the Color's build with MONO set; needs sdcc and python3. Runs in the folder that make.py wrote
MONO=1 exec bash build_ngpc.sh "$@"
