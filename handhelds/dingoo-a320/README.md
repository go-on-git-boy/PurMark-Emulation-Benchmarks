# Dingoo A320 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Dingoo A320 Benchmark.app](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/dingoo-a320/Dingoo%20A320%20Benchmark.app)** (1.8 MB, for the Dingoo A320 with its original system)

No system file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is about twice as hard, and there are no levels to choose: twice the view distance, textures of 128 x 128 points instead of 64 x 64, about twice as many
things in every scene, and 30 pictures a second instead of 20. **Results of version 1 can't be compared.**

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a landscape in 3D with fields, a river, up to about 370 trees and mountains, 18 ships |
| RACE | a road with 28 cars, trees and gates in 3D |
| CROWD | 36 figures and 28 turning crystals on a tiled floor under a planet |
| BATTLE | a large robot and 16 small ones between 32 buildings, with shots, fire and smoke |

Each scene lasts 10.5 seconds at full speed and shows 30 pictures a second. The console has no 3D chip: its processor draws every surface and mixes nine voices
of sound. It is much like our [3DO Benchmark](../../consoles/3do/).

**This one is very heavy.** By calculation our [faster DingooEmu core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/dingoo-a320-dingooemu) needs 19 to 26 % of one processor core of an
Anbernic RG35XX SP, and 38 % for the slowest picture. The unchanged emulator needed 58 to 88 % for version 1, and up to 389 % for its slowest pictures, so version 2 is too heavy for it there.
These numbers are calculated. On the handheld our core took up to 30 %.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **GAME FPS, LOWEST:** pictures a second in the console's own time, **not the speed of the emulator**. They should be 30 everywhere.
- **SAME RUN CHECK:** made from the last picture of every scene. **Version 2 has to show `13BCAE70`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of DingooEmu and in our faster core for 64-bit ARM, in a simulated processor. We know of no other emulator for it. A real console was not there to test it on, and may be slower.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.3 seconds instead of 42.0, with at most 30 % of one processor core, and the right check number. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Dingoo A320 Benchmark.app"` on Ubuntu 24.04 with `gcc-mipsel-linux-gnu` (12.4), python3, numpy and Pillow 13.0.0. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The game isn't made or approved by the makers of the Dingoo.

No library is linked in.
