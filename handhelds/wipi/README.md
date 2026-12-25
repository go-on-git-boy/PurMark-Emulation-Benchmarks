# WIPI Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download wipi-benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/wipi/wipi-benchmark.zip)** (31 KB, for LG Telecom's phones in Korea with the system WIPI, and the emulator wie)

**Don't unpack the download.** Open the zip in [wie](https://github.com/dlunch/wie) as it is.

The phones of KTF want another form of program, which we haven't made.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 40 ships and saucers with light, haze and glowing engines over a land with trees and water |
| RACE | a road between houses with lamps, 30 cars with shadows |
| CROWD | 30 figures of 14 parts each that find their way between crates and push each other |
| BATTLE | 80 balls that push each other, 200 sparks, 10 fires whose picture is made anew every time, 5 beams, 4 large figures |
| Sound | a finished tune in the phone format SMAF for every scene, 7 to 10 notes at once |

The phone's processor draws everything itself, on 240 by 320 points: up to 4,400 pieces with pictures on them in one view. Each scene has 600 steps in real time. When the machine is late, pictures are left out, but at most three in a row, so below 15 pictures a second the run takes longer.

## The result page

| Name | Meaning |
|---|---|
| REAL, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed, and one less in a second is normal. |
| THE RUN TOOK | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Three full runs in wie (its development version of December 2026) on a computer gave the right number, at 60 pictures a second. It is the same number as in our [DoJa Benchmark](../doja/) and [Java Phone Benchmark](../java-phone/), because the same things move.

It has not been run on a handheld, on a real phone or in another emulator. **Nobody has heard its tunes yet.** The emulator took all four and started and stopped them at the right times, but that computer had no device that plays them.

<details>
<summary><b>Build</b></summary>

`bash source/wipi/build.sh wipi-benchmark.zip` on Ubuntu 24.04 with gcc-arm-none-eabi, libnewlib-arm-none-eabi and python3. This gives exactly the file above. No development kit of the phone's maker is needed, and nothing of one is in it.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for our benchmark games. It isn't made or approved by LG Telecom.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
