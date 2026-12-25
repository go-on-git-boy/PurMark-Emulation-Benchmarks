#!/bin/bash
# build.sh OUT.zip : needs python3 only
O=$(realpath -m "$1"); cd "$(dirname "$0")" && python3 hp48.py "$O" ABAAF3D7
