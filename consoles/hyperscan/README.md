# HyperScan Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download HyperScan Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/hyperscan/HyperScan%20Benchmark.bin)** (3.8 MB, a disc image for the Mattel HyperScan)

Open it in RetroArch with the core HyperScanEmu. No BIOS file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, one freely moved line of the picture for every line of the screen, 48 ships and saucers, 80 flakes |
| RACE | a road with bends, every line new, 24 cars and 80 trees in six sizes, sorted by distance |
| CROWD | 110 figures that jump and push each other, 32 crystals, four parts of the picture at different speeds, water in waves |
| BATTLE | a maze, 160 rays and as many textured strips, 24 robots, 50 sparks |
| Sound | two pulses, a triangle and noise, mixed by the program at 22 kHz |

The land, the road and the walls are painted by the program itself, in 320 by 240 points and 65,536 colours. The console's own layers, sprites and voices aren't used, so a fault of the emulator there wouldn't show.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4220 / your measured seconds. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `4CBB8D4C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of HyperScanEmu (0.2.0). It is a very slow emulator: even a fast computer reaches only about half of full speed.

It is far too heavy for an Anbernic RG35XX SP. It has not been run on a handheld or on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh hs "HyperScan Benchmark.bin"` with python3, Pillow and a compiler for the console's processor: binutils 2.42 and gcc 4.9.4, both set up with `--target=score-elf`. gcc needs `--enable-languages=c --enable-obsolete --without-headers`, and only `make all-gcc`.
In `bfd/elf32-score7.c` of binutils the line `abs_value = value - rel_addr;` has to become `abs_value = value ^ rel_addr;`, or every jump backwards is refused on a 64-bit computer. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Mattel.

No library is linked in.
