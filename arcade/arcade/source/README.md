# PurMark CPS-1, version 4: source

    bash cutter/cut.sh dreamcast/source cuts     # the Dreamcast version draws every picture (2.5 minutes, 1.5 GB)
    ALL=1 bash cps/build.sh out                  # out/megaman.zip

Run both from this folder. Needs Ubuntu 24.04 with gcc, gcc-m68k-linux-gnu, sdcc 4.2, python3, python3-numpy, python3-pil, ffmpeg.
`cps/load.h` is the file to change for a harder version. `-DPART=0` to 3 repeats one scene.
