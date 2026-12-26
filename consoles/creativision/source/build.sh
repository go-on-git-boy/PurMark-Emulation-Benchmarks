# build.sh OUT.rom : needs llvm-mos (LLVM_MOS=its folder). tables.c is ready made; draw/ holds the scripts that made it (see NOTES.md)
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"
"$LLVM_MOS/bin/clang" --config "$LLVM_MOS/bin/mos-common.cfg" -nostartfiles -w -Oz -flto -fnonreentrant -DCRV -T crv.ld start.s game.c tables.c -o "$O"; rm -f "$O.elf"
