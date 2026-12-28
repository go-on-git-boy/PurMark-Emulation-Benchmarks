#!/bin/bash
# build.sh OUT.sv : needs python3 with numpy and Pillow, and ca65/ld65 (package cc65); the show's places and tune are in tools/show
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; python3 -B build.py "$O"
