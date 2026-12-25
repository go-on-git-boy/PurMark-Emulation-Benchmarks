# Pokitto Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download pokitto-benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pokitto/pokitto-benchmark.bin)** (28 KB, for the Pokitto, a small open handheld, in the emulator PokittoEmu)

**For emulators only.** The game sets up the screen only as far as the emulator needs it, so a real Pokitto would probably show nothing.

Start it in [PokittoEmu](https://github.com/felipemanga/PokittoEmu):

```sh
PokittoEmu pokitto-benchmark.bin
```

No system file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, 32 trees, 8 saucers, clouds, shots and explosions |
| RACE | a road with curves, trees and 12 cars |
| CROWD | 30 figures that push each other, sorted by depth |
| BATTLE | a walk through a maze with 4 robots |

The game draws 110 by 88 points, and each is shown as 2 by 2 on the screen. Each scene has 168 steps with one picture each, 16 a second. A slow device takes longer for a run.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C25F8201`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on two computers gave the right number in PokittoEmu, built from its source, at full speed.

It has not been run on a handheld or on a real Pokitto. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/pokitto/build.sh pokitto-benchmark.bin` on Ubuntu 24.04 with gcc-arm-none-eabi, libnewlib-arm-none-eabi and python3. This gives exactly the file above. Nothing of the Pokitto library is used.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the Pokitto.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
