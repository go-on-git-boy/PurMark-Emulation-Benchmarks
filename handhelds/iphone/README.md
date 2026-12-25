# iPhone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download iPhone Benchmark.ipa](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/iphone/iPhone%20Benchmark.ipa)** (45 KB, for the first iPhone and iPod touch and later ones up to the iPhone 5, and the emulator touchHLE)

**Don't unpack the download**, it is the whole app. Open it in touchHLE. That program may say that there is no icon, which is true and does no harm.

A real iPhone starts only signed apps, unless it is jailbroken. We haven't tried it on one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 48 ships and saucers with light, haze and glowing engines over a land with up to 1,100 trees and water |
| RACE | a road between houses with lamps, 40 cars with shadows |
| CROWD | 27 figures of 14 parts each that find their way between crates and push each other |
| BATTLE | 100 balls that push each other, 700 sparks, 16 fires whose picture is made anew every time, 8 beams, and the finished view laid over itself four times so that it shines |
| Sound | OpenAL, up to 14 voices at once, all sounds made by formula at the start |

It draws with OpenGL ES 1.1 on 320 by 480 points. Each scene has 600 steps in real time. When the machine is late, pictures are left out, but at most three in a row, so below 15 pictures a second the run takes longer. On an iPad the picture is stretched.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `80D6F397`** and "IS RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Several full runs in touchHLE (its development version of December 2026) on a computer gave the right number, at 30 to 41 pictures a second. That computer has no graphics chip, so **we have never seen it at full speed**, and these speeds say nothing about yours.

It has not been run on a real iPhone. We don't know if touchHLE could run on an Anbernic RG35XX SP. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`LD=arm-apple-darwin11-ld NM=arm-apple-darwin11-nm bash source/iphone/build.sh "iPhone Benchmark.ipa"` on Ubuntu 24.04 with clang 18, python3, and the linker and `nm` of the free [cctools-port](https://github.com/tpoechtrager/cctools-port). We used cctools-port as of 2026-12-24 (commit `7c795a0`). Built on a second computer, the program came out the same except for the order of its list of names. Apple's development kit isn't needed.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Apple.

No library is linked in, and nothing of Apple's development kit is in it.
