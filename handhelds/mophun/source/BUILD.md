# Build

`bash source/mophun/build.sh load.mpn` on Ubuntu 24.04 with gcc-riscv64-unknown-elf and python3. This gives exactly the file above. There is no free compiler for the processor that Mophun phones imitate. So the game is compiled for a RISC-V processor, and our own `rv2pip.py` translates the result.
