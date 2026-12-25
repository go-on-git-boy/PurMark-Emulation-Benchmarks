# Sega CD Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sega CD Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sega-cd/Sega%20CD%20Benchmark.zip)** (unpacked 1.2 MB, for the Sega CD / Mega CD)

Unpack it and copy the folder `Sega CD Benchmark` to your Sega CD games. **Its three files `.cue`, `.bin` and `.gen` have to stay together.**

- **PicoDrive:** start `Sega CD Benchmark.cue`. It needs no BIOS.
- **Genesis Plus GX:** start `Sega CD Benchmark.gen`. This emulator only switches the CD unit on if you have your own BIOS file `bios_CD_U.bin` in its
  system folder.

If the page says "NO SEGA CD UNIT IS HERE", the CD unit wasn't switched on.

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42.1 seconds.

![The title page, the four scenes and the result page](pictures.png)

## Why there are three files

A normal disc for this console needs the maker's BIOS and has to carry a piece of the maker's code. This game has neither. The game is a cartridge
program (`.gen`) that switches on the CD unit's processor, picture chip and sound chip by itself. The disc (`.cue` and `.bin`) holds only a line of text, and is
there so that emulators switch the CD unit on.

## The scenes

The CD unit's processor plays the game, and its picture chip turns and tilts a land of 4096 x 4096 points and up to 48 more things for every
picture. The console's own processor shows them and moves 48 small lights 60 times a second. The FM chip and eight recorded voices of the CD unit
play the music.

| Scene | What it loads |
|---|---|
| FLIGHT | coasts, woods, fields and mountains from above, 26 saucers, planes, balloons and clouds that turn and burst |
| RACE | a closed track with bends, 14 cars that make room for each other, 150 trees, signs and stands, arches |
| CROWD | 28 figures and things on a dance floor that turns and comes near |
| BATTLE | a hall with floor, ceiling and pillars, 16 robots, crystals, shots, explosions |

Each scene is made for 15 pictures a second, lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4213 / your measured seconds.** |
| CONSOLE FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 15 everywhere. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from points of the last picture of each scene. **Version 1 has to show `7B750D5B`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out, or how fast the emulator reads a disc.

## Where it runs

Full runs were made on computers and gave the right SAME RUN CHECK:

- PicoDrive: RetroArch's official x86 core, and the arm64 build 2.01 (b0be121)
- Genesis Plus GX: RetroArch's official x86 core, only with an empty stand-in for the BIOS file and not with a real one. The game uses nothing of that file.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.9 seconds from the first scene to the result page instead of 42.1, with at most 38 % of one processor core, in the core PicoDrive. It has not been run on a real console. It is made for consoles with 60 pictures a second (America, Japan).

PicoDrive draws small notches at the edges of strongly enlarged things in CROWD. That is a fault of this emulator, so the check number leaves out
the lower part of the picture. Things that reach the upper edge of the picture are cut off there by the game itself.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTDIR` on Ubuntu 24.04 with the packages `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3`, `python3-numpy` and `python3-pil`. This gives
exactly the three files in the zip. Add `-DPART=2` to play one scene (0 to 3), for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).

The head of the cartridge contains the words "SEGA MEGA DRIVE", because emulators and later consoles look for them. It is plain text. No logo or
program was copied, and the game isn't made or approved by Sega.
