# NES Benchmark, version 5

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NES Benchmark.nes](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/nes/NES%20Benchmark.nes)** (768 KB, for the Nintendo Entertainment System / Famicom)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, camera, colors and order, as far as the console can, drawn as clean pixel art. It is a cartridge with the MMC3 chip (mapper 4), which most emulators know.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The console has no clock that shows the real time, so the game can't know how long a run really took. At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below, comes closer | the chain as a film of 26 pictures, written while the other page is shown, 53 loudspeakers that come past in perspective, a land of 40 lines that each move by themselves |
| RACE | every car is driven by a smaller car, on a tongue between teeth | a bend for each of 112 lines with pictures of their own, stacks of cars that hop |
| CROWD | the microphone tells the jokes, its stand is the comedian, and the laughter walks in | 512 picture pieces above, 88 lines that ripple, an audience that jumps and opens its eyes |
| BATTLE | the band plays at its own funeral, kittens jump on the strings | 512 picture pieces above, four pictures of the band, 88 lines of stage and audience, 7 kittens |

All four scenes make the console's full **60 pictures a second**. There are no words in them, only a bar that shows how far each one is. The music is a real recording,
played by the console's sample channel. Each scene always has the same steps, whatever the speed.

**Loudspeakers, cars and kittens flicker** when more of them stand side by side. The console can show only 8 sprites in one line. That isn't a fault of the emulator.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- Only a few colors at a time, so large areas have one flat color. The title page is black behind the cat.
- Fewer loudspeakers and cars, and 7 kittens. The cars behind the first one are a little smaller.
- The camera can't turn or tilt: the stage of BATTLE and the finish line of RACE stand still.
- Nothing is see-through: no light beams, no mist.
- The chain of cats moves in 26 steps.

</details>

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED SECONDS | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. |
| YOUR SPEED | **Speed in per cent = 4193 / your measured seconds.** 41.9 seconds are 100 %. |
| NES FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 5 has to show `02F0F0E0`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 5 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

All these full runs were made on computers, gave the right SAME RUN CHECK, and showed 60 pictures a second in every scene:

- FCEUmm: RetroArch's official x86 and arm64 cores
- Nestopia, Mesen and QuickNES: RetroArch's official x86 cores

By calculation an Anbernic RG35XX SP needs about 9 % of one processor core for it. **Version 5 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran there at full speed, with the right
check number. Nobody has listened to version 5 yet, and it has not been run on a real console.

It is made for consoles with 60 pictures a second (America, Japan). At 50 (Europe) the seconds are wrong and lines are torn. The scenes change the picture between two
lines, counted in processor cycles. An emulator without exact timing shows torn lines there.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "NES Benchmark.nes"` on Ubuntu 24.04 with the packages `python3`, `python3-pil` and `python3-numpy`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from the newest release of the llvm-mos SDK (compiler commit 5421e27). With another version the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.
The figures in `source/plain.npz` were drawn by the program of the Dreamcast version, without textures. `source/master/` shows how, it isn't needed for a build.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **From the compiler:** multiply and divide helpers of llvm-mos (compiler-rt), [Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
