#!/bin/bash
# build.sh OUT.a26 : needs cc65 (ca65, ld65), python3 with numpy. Works in a copy, nothing here is changed
set -e; O=$(realpath -m "$1"); B=$(mktemp -d); cp -r "$(dirname "$0")"/. $B/; cd $B; python3 build.py "$O"; [ $(stat -c %s "$O") = 524288 ]; cd /; rm -r $B
