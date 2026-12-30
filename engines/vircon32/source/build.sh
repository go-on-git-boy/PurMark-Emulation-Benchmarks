#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs the Vircon32 tools of github.com/vircon32/ComputerSoftware (folder DevelopmentTools, built with cmake; VT = that folder of programs, VI = its Data/include), ffmpeg
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_vircon32.sh "$O"
