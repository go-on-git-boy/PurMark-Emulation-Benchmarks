# CreatiVision Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download CreatiVision Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/creativision/CreatiVision%20Benchmark.rom)** (18 KB, for the VTech CreatiVision)

Each scene is one still drawing with a few things moving in it.

**The official JollyCV emulator can't start this game.** It knows CreatiVision games only by a list of the old ones and takes every other file for a ColecoVision game. **You need JollyCV with our small fix**, which you build yourself: see [The fix for JollyCV](#the-fix-for-jollycv).

It plays by itself, needs no button, and stays on its result page.

**The emulator needs `bioscv.rom`, a copyrighted start program of the console, in the system folder. It is not in this download.** We ran the game only with a small start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, **not the speed of the emulator**. They should be 25, 10, 50 and 16.6.
- **Check number:** made from everything that moves. **Version 3 has to show `1A0EFE3C`**, and "as it should be".

## Where it runs

- Full runs on a computer gave the right number in JollyCV 2.1.0 with our fix (x86 and arm64), with our own start program.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode, with the right check number. The player reported no slowdown.
- It has not been run on a real console.

## The fix for JollyCV

[jollycv-unknown-creativision-games.patch](jollycv-unknown-creativision-games.patch) adds three lines to the emulator. An unknown file of 18 KB that starts like a CreatiVision game is then started as one. Nothing else changes. The file is source code. A finished emulator isn't in this repository.

```sh
git clone https://github.com/libretro/jollycv && cd jollycv
git checkout 2790d59c7194d29e83f8603ffd7e9da17f11575e
git apply /path/to/jollycv-unknown-creativision-games.patch
make -C libretro
```

This makes `jollycv_libretro.so` for the computer that builds it. For a 64-bit handheld add `platform=unix CC=aarch64-linux-gnu-gcc` to the last command (package `gcc-aarch64-linux-gnu`).

JollyCV is by Rupert Carmichael, under the [BSD license](jollycv-LICENSE.txt), and our fix is under the same license. It isn't part of JollyCV and isn't approved by its maker.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed. The fix for JollyCV
has its own license, see above.
The pictures, letters and program were made for this game, and the notes follow "RIFFAGE" by go-on-git-boy. The car shapes in RACE come from the drawings of our Dreamcast version, which uses [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney (CC0). No start program or logo of the console's maker is in it, and the game isn't made or approved by VTech.

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
