# GBA Benchmark, version 4

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download GBA Benchmark.gba](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gba/GBA%20Benchmark.gba)** (13 MB, for the Game Boy Advance)

The same show as the [Dreamcast version](../../consoles/dreamcast/) of PurMark: its scenes, figures, camera, colors and order, as far as the console can.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What the console calculates anew for every picture |
|---|---|---|
| FLIGHT | a tower of cats, each out of the mouth of the one below, over a land of loudspeakers | the land in perspective line by line, every loudspeaker's place and size, clouds, dust that pulls at itself |
| RACE | cars driven by smaller cars, on a tongue | the bent tongue line by line, teeth, cars, exhaust, clouds, dust |
| CROWD | the microphone tells the jokes, its stand is the comedian | mist, dust, flying eyes, the cats that look around |
| BATTLE | the band plays at its own funeral, kittens jump on the strings | fire, strings, kittens, sparks, dust |

All four scenes make the console's full **60 pictures a second** (version 3 made only 20 in BATTLE). There are no words in them, only a bar that shows how far each one is.
The music is a real recording. Each scene always has the same steps, whatever the speed. It can hardly get heavier: the longest steps fill 96 to 98 % of the console's own time.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- The picture is wider, so it is cut at the top and bottom.
- Cats, cars, comedian, band and kittens are pictures taken from the Dreamcast models, moved in every step. The console can't draw such models itself.
- The land is flat, without hills. Loudspeakers have 8 sizes.
- Mist only in CROWD, exhaust only from the two nearest cars.
- Every other string is drawn, and it stays straight.
- The result page has no points and no "last" and "best", because the cartridge has no clock and no save memory.

</details>

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. |
| YOUR SPEED | **Speed in per cent = 4219 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 4 has to show `1708454A`**, and "as it should be". Another number means that the emulator calculated something differently. |

The file got quieter sounds in CROWD on December 25, 2026. The number and the version stay the same.

The scenes stay the same within a version, so **compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out. It doesn't test save memory, the link cable or the
clock in some cartridges.

## Where it runs

All these full runs were made on computers, without a BIOS file, gave the right SAME RUN CHECK, and showed 60 pictures a second in every scene:

- RetroArch's official x86 cores: gpSP, mGBA, VBA Next, Beetle GBA and VBA-M
- mGBA and gpSP as handhelds have them, as arm64 cores on a computer

By calculation an Anbernic RG35XX SP needs up to 46 % of one processor core for it with mGBA, and up to 9 % with gpSP.

- **Version 4 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- It has not been run on a real Game Boy Advance, and nobody has listened to version 4 yet.
- The place for the maker's logo in the head of the cartridge is empty, because that logo is copyrighted. A real console refuses to start such a
  cartridge, and so may an emulator that starts with the original BIOS. Emulators without a BIOS file start it.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "GBA Benchmark.gba"` on Ubuntu 24.04 with the packages `gcc`, `gcc-arm-none-eabi` (13.2.1), `python3`, `python3-pil`, `python3-numpy` and `ffmpeg`, in about 2.5 minutes.
This gives exactly the file above, in the folder `source`. It draws all figures with the program of the Dreamcast version, which is in `source/dreamcast`.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks:** [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: the divide helper of GCC's libgcc, under the GPL 3 with the
[GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which allows using it in programs with any license.
