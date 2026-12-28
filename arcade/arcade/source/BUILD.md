# Build

From `source/`, on Ubuntu 24.04 with gcc, gcc-m68k-linux-gnu, sdcc 4.2, python3, numpy, Pillow and ffmpeg (needs 1.5 GB):

    bash cutter/cut.sh dreamcast/source cuts
    ALL=1 bash cps/build.sh out

`out/megaman.zip` is exactly the file in the download.
