# 32X Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download 32X Benchmark.32x](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/32x/32X%20Benchmark.32x)** (4 MB, for the Sega 32X, the add-on for the Genesis / Mega Drive)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The console has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

Both SH2 processors of the 32X work on every picture: they turn corners, light, sort and draw textured surfaces. The Genesis shows the background,
its sound processor (Z80) plays music on the FM chip, and the 32X's two sound channels play along.

| Scene | What it loads |
|---|---|
| FLIGHT | land of 18 x 18 textured cells with hills and a river, about 110 trees, 11 ships, haze in the distance |
| RACE | a hilly course with 18 pieces in sight, 14 cars that make room for each other, trees, houses, arches, exhaust smoke |
| CROWD | 26 figures with six moving parts each that run, jump and push each other, shadows, pillars, crystals |
| BATTLE | a large walking robot, 8 small ones, 16 houses, up to 72 shots, see-through fire and smoke |

There are 58 textures of 64 x 64 points in 12 brightnesses. Each scene is made for 15 pictures a second, lasts 10.5 seconds at full speed and always
has the same steps of the game, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| FIRST SCENE TO HERE | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 15 everywhere. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves and from points of the last picture of each scene. **Version 1 has to show `5881B724`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Full runs were made on computers in PicoDrive: RetroArch's official x86 core, and the arm64 build 2.01 (b0be121). All gave the right SAME RUN CHECK.
- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.5 seconds from the first scene to the result page instead of 42.0, with at most 47 % of one processor core, in the core PicoDrive. It has not been run on a real console. A real console probably won't start it: cartridges for it contain a start program
  by Sega, and this one has its own instead. It could also be slower there, because PicoDrive doesn't count waiting for slow memory.
- It is made for consoles with 60 pictures a second (America, Japan).
- Land and road jump a little where a surface passes the edge of the screen close to the eye, and the land in FLIGHT ends before the mountains.
  That is how the game is, not a fault of the emulator.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "32X Benchmark.32x"` on Ubuntu 24.04 with the packages `gcc-sh-elf`, `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3`, `python3-numpy`
and `python3-pil`. This gives exactly the file above. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

Parts by others that are linked into it: a few shift and divide routines of GCC's libgcc, under the GPL 3 with the
[GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), and helpers of the [SDCC](https://sdcc.sourceforge.net/) compiler, under the GPL
with a linking exception. Both allow using them in programs with any license.

The head of the cartridge contains the words "SEGA 32X", by which emulators know the system. It is plain text. No logo or program was copied, and the
game isn't made or approved by Sega.
