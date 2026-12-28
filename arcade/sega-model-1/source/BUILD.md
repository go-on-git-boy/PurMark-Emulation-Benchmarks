# Build

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc, gcc-riscv64-unknown-elf, gcc-m68k-linux-gnu and python3. There is no C compiler for the board's processor, so our own program `v60.py` turns the output of the RISC-V compiler into its code. Two builds on the computer where it was made gave the same `vr.zip`. We haven't built it on a second one.
