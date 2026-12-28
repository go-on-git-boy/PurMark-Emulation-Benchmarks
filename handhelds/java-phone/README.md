# Java Phone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Java Phone Benchmark.jar](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/java-phone/Java%20Phone%20Benchmark.jar)** (27 KB, for phones and emulators with Java (MIDP 2.0, CLDC 1.0))

No other file is needed. A small [.jad file](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/java-phone/Java%20Phone%20Benchmark.jad) lies beside it for those that want one.

- **RetroArch, FreeJ2ME-Plus 1.53:** set the core option "LCD Backlight Color" to "Disabled". Its preset is "Green", and that version then colours every game green.
- The core needs Java on the computer, and its own file `freej2me_plus-lr.jar` in RetroArch's system folder.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds from FLIGHT to the result page, 42 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

If it is slower than that, the run takes longer.

## Where it runs

A full run on a computer in FreeJ2ME-Plus 1.53 (RetroArch 1.22.2) gave the right number, 42.0 seconds and 58 to 59.4 pictures a second. The maker of the game got 60.0 there, and full speed in an older FreeJ2ME too. Newer test versions of FreeJ2ME-Plus crashed at the start here.

It has not been run on a handheld, or on a real phone, where most would be far too slow for it. The core of SquirrelJME couldn't load the file.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game.

No library is in the file.
