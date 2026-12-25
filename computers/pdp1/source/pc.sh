#!/bin/bash
# pc.sh OUTFOLDER : the game on a PC
cd "$(dirname "$0")"; T=$(mktemp -d); python3 -c "
import sys; sys.path.insert(0,'.'); import tables,settings; tables.write('$T/tables.h',settings.TEXT)
open('$T/pics.h','w').write('static const int PICS[]={'+','.join(map(str,tables.PICS))+'};')"
mkdir -p "$1"; gcc -O1 -w -fsanitize=undefined,address -I$T -I. pc.c -o $T/pc && $T/pc "$1"; rm -rf $T
