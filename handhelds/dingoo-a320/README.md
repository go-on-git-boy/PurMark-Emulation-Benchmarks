# Dingoo A320 Benchmark, version 1

**[Download Dingoo A320 Benchmark.app](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/dingoo-a320/Dingoo%20A320%20Benchmark.app)** (792 KB, for the Dingoo A320 with its original system)

No system file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how
long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a landscape in 3D with fields, a lake, trees and mountains, ships |
| RACE | a road with cars, trees and gates in 3D |
| CROWD | 24 figures and turning crystals on a tiled floor under a planet |
| BATTLE | a large robot and small ones between buildings, with shots, fire and smoke |

Each scene lasts 10.5 seconds at full speed and shows 20 pictures a second. The console has no 3D chip: its processor draws every surface and mixes nine voices
of sound. It is much like our [3DO Benchmark](../../consoles/3do/).

**This one is very heavy.** By calculation the unchanged emulator needs up to 389 % of one processor core of an Anbernic RG35XX SP for its slowest pictures.
Our [faster DingooEmu core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/dingoo-a320-dingooemu) needs at most 41 % for them. That is not a measurement.

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **GAME FPS, LOWEST:** pictures a second in the console's own time, **not the speed of the emulator**. They should be 20 everywhere.
- **SAME RUN CHECK:** made from the last picture of every scene. **Version 1 has to show `F87BE3DD`**, and "as it should be". Another number means that the emulator
  calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of DingooEmu 0.4.0 on a computer gave the right number. A real console was not there to test it on, and may be slower.

It has not been run on a handheld yet. Nobody has listened to its sound yet.

## Build

`bash source/build.sh "Dingoo A320 Benchmark.app"` on Ubuntu 24.04 with `gcc-mipsel-linux-gnu` (12.4), python3, numpy and Pillow 13.0.0. This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The game isn't made or approved by the makers of the Dingoo.

No library is linked in.
