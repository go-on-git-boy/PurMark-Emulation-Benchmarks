# CreatiVision Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download CreatiVision Benchmark.rom](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/creativision/CreatiVision%20Benchmark.rom)** (18 KB, for the VTech CreatiVision)

**The official JollyCV emulator can't start this game.** It knows CreatiVision games only by a list of the old ones and takes every other file for a ColecoVision game. **You need JollyCV
with our small fix**, which you build yourself: see [The fix for JollyCV](#the-fix-for-jollycv).

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**The emulator needs `bioscv.rom`, a copyrighted start program of the console, in the system folder. It is not in this download.** We ran the game only with a small
start program of our own (`source/mkstart.py`). **It is untested with the original.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own
time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is much heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The number after "at" is how many new pictures the game makes a second.

| Scene | Version 1 | Version 2 |
|---|---|---|
| FLIGHT | 10 saucers at 25 | 16 saucers (with them all 32 figures of the chip are used) and moving hills at 25 |
| RACE | 6 cars and 8 trees at 8.3 | 12 cars and 12 trees at 10 |
| CROWD | 18 figures at 25 | 30 figures at 50 |
| BATTLE | 6 robots, view 16 rows high at 16.6 | 12 robots, view 20 rows high at 16.6 |

FLIGHT is 1.6 times as heavy, not twice: the chip has no more figures.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 25 | a ground of stripes that comes nearer, saucers and ships |
| RACE | 10 | a road that bends, bent line by line, cars, striped land |
| CROWD | 50 | figures that run, jump and push each other on several floors |
| BATTLE | 16.6 | a maze, one ray for each strip of the picture, robots |

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The pictures a second are what the
old console can do. They don't mean that the emulator is slow.

The console has 50 pictures a second. The game makes a new one of its own as often as the table says.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 2 has to show `1A0EFE3C`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run in RetroArch on a computer gave the right check number, in the x86 core of JollyCV 2.1.0 with our fix and with our own start program. The official core refused the game. The
ColecoVision Benchmark ran the same with and without the fix.

On one handheld, an Anbernic RG35XX SP with our own system, it ran at full speed with the right check number: 41.8 seconds from the first scene to the result page instead of 42, with at most 36 % of one processor core. **That was JollyCV with our fix and one more change, which isn't here:** the emulator tells the player that this console has 50 pictures a second, but not the 50 Hz region. With the fix alone, that player followed its 60 Hz screen, and the run took 35.5 seconds, **about 18 % too fast**. It has not been run on a real console. Nobody has listened to its sound yet.

## The fix for JollyCV

[jollycv-unknown-creativision-games.patch](jollycv-unknown-creativision-games.patch) adds three lines to the emulator. An unknown file of 18 KB that starts like a CreatiVision game is then started as one. Nothing else changes.
The file is source code. A finished emulator isn't in this repository.

```sh
git clone https://github.com/libretro/jollycv && cd jollycv
git checkout 2790d59c7194d29e83f8603ffd7e9da17f11575e
git apply /path/to/jollycv-unknown-creativision-games.patch
make -C libretro
```

This makes `jollycv_libretro.so` for the computer that builds it. For a 64-bit handheld add `platform=unix CC=aarch64-linux-gnu-gcc` to the last command (package `gcc-aarch64-linux-gnu`). That
version was built, but never run.

JollyCV is by Rupert Carmichael, under the [BSD license](jollycv-LICENSE.txt), and our fix is under the same license. It isn't part of JollyCV and isn't approved by its maker.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build-crv.sh "CreatiVision Benchmark.rom"` on Ubuntu 24.04 with python3. `LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release
of the llvm-mos SDK (used: clang 24.0.0git, commit a40207a). With another version of the compiler the file can come out a little different.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed. The fix for JollyCV
has its own license, see above.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by VTech.

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
