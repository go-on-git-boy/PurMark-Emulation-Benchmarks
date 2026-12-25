# Java Phone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Java Phone Benchmark.jar](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/java-phone/Java%20Phone%20Benchmark.jar)** (27 KB, for phones and emulators with Java (MIDP 2.0, CLDC 1.0))

No other file is needed. A small [.jad file](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/java-phone/Java%20Phone%20Benchmark.jad) lies beside it for those that want one.

- **RetroArch, FreeJ2ME-Plus 1.53:** set the core option "LCD Backlight Color" to "Disabled". Its preset is "Green", and that version then colours every game green.
- The core needs Java on the computer, and its own file `freej2me_plus-lr.jar` in RetroArch's system folder.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 40 aircraft over hills with a forest; up to about 1,700 textured pieces a picture |
| RACE | 30 cars between houses, lamps and trees; about 2,000 pieces |
| CROWD | 30 jointed figures that chase each other between crates; about 2,400 pieces |
| BATTLE | 80 balls that hit each other, 4 large figures, 10 fires whose picture is calculated anew for every step, 200 sparks, light beams; about 4,500 pieces |

The program draws everything itself, point by point, on 240 x 320 points, and uses no 3D part of the phone. So it measures how fast the emulator runs Java. On a screen of another size the picture is made to fit. Each scene has 600 steps. When the emulator is slow, up to four steps share one picture. If it is slower than that, the run takes longer.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds from FLIGHT to the result page, 42 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer in FreeJ2ME-Plus 1.53 (RetroArch 1.22.2) gave the right number, 42.0 seconds and 58 to 59.4 pictures a second. The maker of the game got 60.0 there, and full speed in an older FreeJ2ME too. Newer test versions of FreeJ2ME-Plus crashed at the start here.

It has not been run on a handheld, or on a real phone, where most would be far too slow for it. Nobody has listened to its sound yet, only its loudness was measured. The core of SquirrelJME couldn't load the file.

<details>
<summary><b>Build</b></summary>

`JDK8=/path/to/jdk8 bash source/java/build.sh "Java Phone Benchmark.jar"` with a JDK 8, ProGuard and python3. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game.

No library is in the file.
