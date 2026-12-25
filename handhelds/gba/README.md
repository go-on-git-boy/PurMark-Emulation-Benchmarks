# GBA Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download GBA Benchmark.gba](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gba/GBA%20Benchmark.gba)** (256 KB, for the Game Boy Advance)

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows
the real time, so it can't know how long a run really took. At full speed, it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 3</b></summary>

The program of every scene now runs from the console's fast memory instead of from the cartridge, so the console gets much more done in the same time.
That time is filled with pictures that the processor works out anew. **Results of versions 1 and 2 can't be compared.**

- FLIGHT: two planets that turn, every point of them looked up on a ball and lit.
- RACE: 30 cars and 90 trees instead of 22 and 66, and a layer of moving clouds that is worked out anew.
- CROWD: every figure looks at a third more others, and see-through flames burn at the bottom.
- BATTLE: some walls of moving light, and 40 lights that float about.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | turning land with a new matrix on every line, a second turning layer of clouds, haze, 31 ships and saucers that all turn, 92 snowflakes, two turning planets of 64 x 64 points |
| RACE | 60 | a road bent anew on every line, haze, 30 cars and 90 trees, scaled, clouds of 256 x 64 points added up from two moving noises |
| CROWD | 60 | 108 figures that run, jump and push each other, 12 crystals, four moving layers, two beams of light made of windows and blending, flames of 256 x 32 points |
| BATTLE | 20 | a maze with textured walls, floor and ceiling, 240 x 160 points, each calculated by the processor, wall textures of 64 x 64 points, walls of moving light, 24 robots, 48 sparks, 40 floating lights |

The processor mixes 12 voices of sound at 26758 Hz.

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.

It can hardly get heavier: the longest steps fill 90 to 98 % of the console's own time. With more to do, the emulated console would only
show fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| GBA FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 60, 60 and 20. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 3 has to show `D1B6EF64`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so **compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test save memory, the link cable or the
clock in some cartridges.

## Where it runs

All these full runs were made on computers, without a BIOS file, and gave the right SAME RUN CHECK:

- RetroArch's official x86 cores: gpSP, mGBA, VBA Next, Beetle GBA and VBA-M
- our [mGBA](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/gba-mgba) and [gpSP](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/gba-gpsp) for handhelds, as arm64 cores on a computer

We estimate the load on one core of an Anbernic RG35XX SP with the usual mGBA: FLIGHT 64 %, RACE 50 %, CROWD 67 %, BATTLE 52 %. That is a calculation, not a measurement.

- **Version 3 has not been run on a handheld yet.** Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.6 seconds from the first scene to the result page instead of 42.2, with at most 64 % of one processor core. The core wasn't noted, it was most likely mGBA.
- It has not been run on a real Game Boy Advance, and nobody has listened to version 3 yet.
- The place for the maker's logo in the head of the cartridge is empty, because that logo is copyrighted. A real console refuses to start such a
  cartridge, and so may an emulator that starts with the original BIOS. Emulators without a BIOS file start it.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "GBA Benchmark.gba"` on Ubuntu 24.04 with the packages `gcc-arm-none-eabi` (13.2.1), `python3` and `python3-pil`.
This gives exactly the file above, in the folder `source`. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

One part by others is linked into it: the divide helper of GCC's libgcc, under the GPL 3 with the
[GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which allows using it in programs with any license.
