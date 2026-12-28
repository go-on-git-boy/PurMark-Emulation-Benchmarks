# Build

`LLVM_MOS=/path/to/llvm-mos bash source/make.sh OUTPUT-FOLDER` on Ubuntu 24.04 with `gcc` and `g++` (with `-m32`), `python3`, `python3-numpy`, `python3-pil` and `ffmpeg`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler (clang 24.0.0git, commit 5421e27). It builds the TurboGrafx-16, SuperGrafx and TurboGrafx-CD versions, about 35 minutes on 4 processors, and needs a processor of the x86-64-v3 level.
