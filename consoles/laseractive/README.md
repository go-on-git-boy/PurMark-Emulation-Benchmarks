# LaserActive Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download LaserActive Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/laseractive/LaserActive%20Benchmark.zip)** (9.1 MB, for the Pioneer LaserActive (1993) with the NEC pack: a LaserDisc of our own and our own start file)

**It is for emulators only and can't run on a real LaserActive.** The console always starts with the program of its NEC pack. Our game takes the place of that program, and the disc plays behind it.

Unpack it. Copy `pac-n10.bin` into the system folder of RetroArch, then open `LaserActive Benchmark.mmi` with the core Geargrafx. **If you have the console's own `pac-n10.bin`, keep a copy of it and put it back afterwards:** real discs need that one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What the console draws | What the disc shows behind it |
|---|---|---|
| FLIGHT | A land in perspective, every line moved, 14 ships and saucers, 20 flakes | Clouds, a sun, three rows of mountains |
| RACE | A road with bends, every line new, 20 cars and 56 trees in six sizes, sorted by distance | Sunset behind a city with lit windows |
| CROWD | 64 figures that jump and push each other, 16 crystals, water in waves | A night sky with stars, clouds, birds, an airship |
| BATTLE | A maze with 32 rays, 19 robots, 24 sparks | A flight through a tunnel of rings and stars |

Behind the game the disc shows clouds and mountains, a sunset over a city, a night sky with stars, and a flight through a tunnel. **If the sky is black, the disc isn't playing.** The check number doesn't cover it. The disc also plays wind, an engine, water and a machine. The game itself is the same as our [TurboGrafx-16 Benchmark](../turbografx-16/).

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

**It will be too slow on an Anbernic RG35XX SP.** By calculation it needs about 220 % of one processor core in FLIGHT and RACE. It has not been run there. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=pac-n10.bin LLVM_MOS=FOLDER bash source/build.sh "LaserActive Benchmark.mmi"` with [llvm-mos](https://github.com/llvm-mos/llvm-mos-sdk), python3 and Pillow. This gives exactly the two files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The game, film, sound, pictures and letters were all made for our benchmark games. No logo or program of the makers is in it, and the game isn't made or approved by Pioneer or NEC.

No library is linked in.
