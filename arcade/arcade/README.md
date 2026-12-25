# Arcade Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arcade Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/arcade/Arcade%20Benchmark.zip)** (1.1 MB, for the CPS-1 arcade board with a 12 MHz processor)

Unpack it once. Inside is the game, `pnickj.zip`. **Keep that name and don't unpack that file.**

- **MAME 2003-Plus, MAME 2003, MAME 2000:** copy `pnickj.zip` to your arcade games and start it.
- **FBNeo:** copy `pnickj.zip` to your arcade games **and also** to the folder `fbneo/patched` in RetroArch's system (BIOS) folder. Then start the one in
  your games. Without the second copy FBNeo says that files are missing.

If you own the old game with this file name, keep the two files in different folders, and take ours out of `fbneo/patched` to play the old one.

It plays by itself, needs no button or coin and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The board has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## Why the file is called pnickj

Arcade emulators have no empty board for new games. They only know a fixed list of old games, and find each one by the names of its file and chips.
This benchmark uses the place of Pnickies (Japan), because that game ran on the right board. **Nothing of that game is in it**: no program,
picture, sound or text. All chips hold our own data, and their check sums differ from those of the old game, so programs that check game collections
don't take it for the original. It isn't made or approved by Capcom.

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | land in perspective, tilted line by line, mountains, see-through haze, 68 ships that turn and bump into each other, nightfall that changes all colours |
| RACE | 60 | a road bent anew on every line, 20 cars that make room for each other, 46 trees, in 10 sizes |
| CROWD | 60 | 46 figures that run, jump on platforms and push each other, 14 crystals, a planet, haze |
| BATTLE | 60 | a robot as large as the screen that shakes line by line, 8 walking robots, up to 160 shots and explosions, rain, flashes of light |

The sound has 8 voices of the FM chip and recorded drums, played by a second processor (Z80).

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.
It can hardly get heavier, because the scenes already fill 86 to 95 % of the board's processor in their heaviest pictures.

## The result page

| Name | Meaning |
|---|---|
| FIRST SCENE TO HERE | How long the run took in the board's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 everywhere. Less means that the emulated board itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `B52FB45A`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

All these full runs were made on computers in RetroArch's official x86 cores, and gave the right SAME RUN CHECK:

| Emulator | GAME FPS |
|---|---|
| FBNeo | 60, 60, 60, 60 |
| MAME 2003-Plus | 60, 60, 60, 60 |
| MAME 2003 | 31.7, 45.1, 52.3, 59.6 |
| MAME 2000 | 46.2, 60, 57.6, 60 |

- MAME 2003 and MAME 2000 emulate the board more slowly than it was, so a run takes longer there. Don't compare them with the others.
- MAME 2003-Plus and MAME 2003 show a box "Copyright Warning" for the first seconds, as for every game. It goes away by itself.
- It doesn't start in FB Alpha 2012 CPS-1, which accepts only the check sums of the old games, or in MAME 2010.
- MAME 2000 leaves a few lines of the last scene at the lower edge of the result page.
- In FLIGHT, small jumps of colour show where parts of the land change their colours. That is a flaw of the game, not of the emulator.
- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.8 seconds from the first scene to the result page instead of 42, with at most 51 % of one processor core, in the core FBNeo. It has not been run on a real board.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTDIR` on Ubuntu 24.04 with the packages `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3`, `python3-numpy` and `python3-pil`.
This gives exactly the file `pnickj.zip` of the download. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

One part by others is linked into its sound program: helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
