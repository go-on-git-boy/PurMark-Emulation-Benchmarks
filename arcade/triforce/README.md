# Triforce Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Triforce Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/triforce/Triforce%20Benchmark.zip)** (176 KB, for the Triforce, an arcade board made of GameCube parts)

Unpack it. Open the `.gcm` in a Dolphin from 2026 or later. An older one starts it as a GameCube disc. No system file is needed. Dolphin shows two harmless messages at the start, "Unknown game ID" and that `segaboot.gcm` is missing. Close them.

**This is far too heavy for an Anbernic RG35XX SP.** The game is meant for a computer.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What is in it | Triangles a picture, up to | More for the shadows, up to |
|---|---|---|---|
| FLIGHT | 14 planes in turns over an island with mountains, a lake, water with waves and a forest | 45,000 | 3,000 |
| RACE | 12 cars on a ring road through a city in the evening, seen from cameras that change | 16,000 | 6,000 |
| CROWD | 110 people with moving arms and legs on a square with a bandstand, houses around it, coloured lights | 29,000 | 37,000 |
| BATTLE | 8 walking machines and 28 flying ones that shoot at each other in a canyon | 18,000 | 12,000 |

The game is our [GameCube Benchmark](../../consoles/gamecube/) with the start of the arcade board. Every picture is drawn three times: the shadows as the sun sees them, the scene, and a small blurred copy that makes bright things glow. Light, fog, see-through water with waves. Music and noises are calculated while playing. Each scene has 630 steps, 60 a second.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `09408C3B`** and turns green. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Dolphin (2609). That computer had no graphics chip and was much too slow. On such a computer, set Dolphin to a single core (core option "dolphin_main_cpu_thread" = disabled), or the page shows fewer pictures.

It has not been run in Dolphin's own program, or on a real board, which starts only discs of its maker. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` with devkitPro (devkitPPC r51, libogc 3.2.1), or with Docker alone. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Nintendo, Sega or Namco.

Parts by others that are linked into it:

- [libogc](https://github.com/devkitPro/libogc), newlib and libgcc ([their licenses](LICENSES-LIBRARIES.txt))
