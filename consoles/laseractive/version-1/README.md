# LaserActive Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download LaserActive Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/laseractive/version-1/LaserActive%20Benchmark.zip)** (9.1 MB, for the Pioneer LaserActive (1993) with the NEC pack: a LaserDisc of our own and our own start file)

**It is for emulators only and can't run on a real LaserActive.** The console always starts with the program of its NEC pack. Our game takes the place of that program, and the disc plays behind it.

Unpack it. Copy `pac-n10.bin` into the system folder of RetroArch, then open `LaserActive Benchmark.mmi` with the core Geargrafx. **If you have the console's own `pac-n10.bin`, keep a copy of it and put it back afterwards:** real discs need that one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4220 / your measured seconds. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 30, 30 and 20. |
| CHECK | A number made from everything that moves. **Version 1 has to show `A817A8F2`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Geargrafx (1.8.11), and the disc was seen in every scene. We know of no other emulator that plays discs of the NEC pack.

**It ran on an Anbernic RG35XX SP** on 2026-12-28 at full speed, with the right check number, with [our faster core](https://github.com/go-on-git-boy/h700-core-pack). The original core is too slow there.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The game, film, sound, pictures and letters were all made for our benchmark games. No logo or program of the makers is in it, and the game isn't made or approved by Pioneer or NEC.

No library is linked in.
