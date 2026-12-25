# GBA Benchmark, version 2

**[Download GBA Benchmark.gba](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/gba/GBA%20Benchmark.gba)** (192 KB, for the Game Boy Advance)

It plays by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows
the real time, so it can't know how long a run really took. At full speed, it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## New in version 2

It is much heavier than version 1, and there are no levels to choose any more: the one run is what level 2 was before.
**Results of version 1 can't be compared with these.**

**Corrected on 24 December 2026:** the first file of version 2 was silent in every emulator. The scenes, times and check number are the same, so
its results can still be compared.

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 60 | turning land with a new matrix on every line, a second turning layer of clouds, haze, 31 ships and saucers that all turn, 92 snowflakes |
| RACE | 60 | a road bent anew on every line, haze, 22 cars and 66 trees, scaled |
| CROWD | 60 | 108 figures that run, jump and push each other, 12 crystals, four moving layers, two beams of light made of windows and blending |
| BATTLE | 20 | a maze with textured walls, floor and ceiling, 240 x 160 points, each calculated by the processor, wall textures of 64 x 64 points, 24 robots, 48 sparks |

The processor mixes 12 voices of sound at 26758 Hz.

Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.

It can hardly get heavier, because it already brings the console close to its limit. With twice as much to do, the emulated console would only
show fewer pictures a second.

## The result page

| Name | Meaning |
|---|---|
| AT FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. **Speed in per cent = this time x 100 / your measured seconds.** The page does the first part of the sum for you. |
| GBA FPS, lowest | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60, 60, 60 and 20. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `59E58809`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so **compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test save memory, the link cable or the
clock in some cartridges.

## Where it runs

All these full runs were made on computers, without a BIOS file, and gave the right SAME RUN CHECK:

- RetroArch's official x86 cores: gpSP, mGBA, VBA Next, Beetle GBA and VBA-M
- gpSP v1.1.0 (6d362f6), arm64 build

- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.6 seconds from the first scene to the result page instead of 42.2, with at most 64 % of one processor core. The core wasn't noted, it was most likely mGBA. Our [faster build of gpSP](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/gba-gpsp) hasn't been run there yet, and neither has our [faster mGBA](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/gba-mgba). The benchmark has not been run on a real Game Boy Advance.
- The place for the maker's logo in the head of the cartridge is empty, because that logo is copyrighted. A real console refuses to start such a
  cartridge, and so may an emulator that starts with the original BIOS. Emulators without a BIOS file start it.

## Build

`bash source/build.sh "GBA Benchmark.gba"` on Ubuntu 24.04 with the packages `gcc-arm-none-eabi` (13.2.1), `python3` and `python3-pil`.
This gives exactly the file above, in the folder `source`. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring,
or `-DHEAVY=0` to make it as heavy as version 1.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

One part by others is linked into it: the divide helper of GCC's libgcc, under the GPL 3 with the
[GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which allows using it in programs with any license.
