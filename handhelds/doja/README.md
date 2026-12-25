# DoJa Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DoJa Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/doja/DoJa%20Benchmark.zip)** (28 KB, for Japanese i-mode phones with DoJa 4.0 or later, and their emulators)

Unpack it. It holds the game (`.jar`) and its small description (`.jam`). Keep both in one folder. In the emulator openDoJa open the `.jam` file, or:

```sh
java -jar opendoja.jar --run-jam "DoJa Benchmark.jam"
```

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

This is our [Java Phone Benchmark](../java-phone/), moved to the screen and sound of these phones. The program draws everything itself, point by point, on 240 x 320 points, and uses no 3D part of the phone. So it measures how fast the emulator runs Java. Each scene has 600 steps. When the emulator is slow, up to four steps share one picture. If it is slower than that, the run takes longer.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds from FLIGHT to the result page, 42 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in openDoJa 0.2.6 with Java 25: 59.6 to 60 pictures a second and 42.0 seconds. We built openDoJa without its parts for Flash and 3D hardware, which this game doesn't use.

It has not been run on a real phone, where most would be far too slow for it. An Anbernic RG35XX SP has no emulator for these phones. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`JDK8=/path/to/jdk8 bash source/build.sh "DoJa Benchmark.jar"` with a JDK 8, ProGuard and python3. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game. It isn't made or approved by NTT DOCOMO.

No library is in the file.
