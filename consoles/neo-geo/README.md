# Neo Geo Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Neo Geo Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/neo-geo/Neo%20Geo%20Benchmark.zip)** (88 KB, a cartridge for the Neo Geo AES, with our own start files)

Unpack it. The console starts through programs of its own, which are copyrighted and not in this download. In their place we made `aes.zip`, which starts this cartridge.

- **You have no `aes.zip`:** put ours into the emulator's system folder. In RetroArch use the core Geolith, set its system type to AES, and open `Neo Geo Benchmark.neo`.
- **You have a real `aes.zip`: don't replace it.** Keep a second system folder for this game. It is untested with the real files.

For MAME, `source/mame.py` makes a list of software with only this game in it. The command stands in that file. FBNeo only takes games from its own list, so it can't start this one.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.3 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT, 30 pictures a second | land with stripes that come nearer, every second line of it gets a new place and one of two lists of colours by an interrupt, a ship, others that turn away from each other, flakes; 160 things |
| RACE, 30 | a road that bends, bent in the same way; cars and trees are made smaller by the chip, in six sizes, sorted by distance; 108 things |
| CROWD, 30 | figures that run, jump and push each other on floors, water in waves; 140 things |
| BATTLE, 30 | a maze, one ray for each column of 5 points, 64 upright strips of stone pictures, each made as high as it has to be by the chip, robots and sparks; 58 things |

It is the same game as our [Neo Geo CD Benchmark](../neo-geo-cd/), version 2, with the same amounts and the same check number, so the two can be compared. Here nothing is loaded.

It isn't for the arcade board MVS, which wants a piece of the maker's own program in every cartridge.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | Divide 4230 by your measured seconds. 42.3 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30, 30, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `1E1F7785`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in the core Geolith (official x86 version) and in MAME 0.264.

On one handheld, an Anbernic RG35XX SP with our own system, it ran at full speed with the right number in Geolith: 42.6 seconds instead of 42.3, 30 pictures a second in every scene, and at most 77 % of one processor core. That was with our own `aes.zip`.

It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc-m68k-linux-gnu, sdcc 4.2, python3 and Pillow. A second build from the source here gave exactly the same files.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by SNK.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
