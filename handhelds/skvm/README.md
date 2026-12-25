# Korean Phone Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Korean Phone Benchmark.jar](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/skvm/Korean%20Phone%20Benchmark.jar)** (27 KB, for SK Telecom's phones in Korea with the Java system SK-VM, and the emulator wie)

**Don't unpack the download.** Open it in [wie](https://github.com/dlunch/wie) as it is.

It is a lighter game than our [Java Phone Benchmark](../java-phone/), which reaches only about 3 pictures a second in wie.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | fields in perspective, 32 trees, 8 saucers, clouds, shots and explosions |
| RACE | a road with curves, trees and 12 cars |
| CROWD | 30 figures that push each other, sorted by depth |
| BATTLE | a walk through a maze, 30 rays for every picture, 4 robots |
| Sound | one phone tune (SMAF) for each scene, played by the phone's sound chip |

The picture has 240 by 304 points. The white strip below it belongs to the phone. Java works out the game, and the phone's own commands draw it. Each scene has 168 steps with one picture each, 16 a second. A slow device takes longer for a run.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `319154D0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Three full runs in wie (its development version of December 2026) on a computer gave the right number, at full speed.

It has not been run on a handheld, on a real phone or in another emulator. **Nobody has heard its tunes yet.** The emulator took all four, but that computer had no device that plays them.

<details>
<summary><b>Build</b></summary>

`JDK8=FOLDER bash source/skvm/build.sh "Korean Phone Benchmark.jar"` with a JDK 8, ProGuard and python3. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sound and letters were all made for this game. It isn't made or approved by SK Telecom.

No library is in the file.
