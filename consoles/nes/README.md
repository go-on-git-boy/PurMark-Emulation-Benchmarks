# NES Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download NES Benchmark.nes](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/nes/NES%20Benchmark.nes)** (768 KB, for the Nintendo Entertainment System / Famicom)

In the new look of PurMark, with the cat. It is a cartridge with the MMC3 chip (mapper 4), which most emulators know.

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The console has no clock that shows the real time, so the game can't know how long a run really took. At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | an endless tower of cats, each out of the mouth of the one below | a land of loudspeakers in perspective, 88 lines that each move by themselves, 16 flying cats that bounce off each other, sparks |
| RACE | every car is driven by a smaller car, on a tongue | a bend for each of 88 lines, 9 stacked cars and 12 teeth in 6 sizes, an eye that follows you |
| CROWD | the microphone tells the jokes, its stand is the comedian | 40 cats drawn anew while they look around and jump, 88 lines in waves, green clouds |
| BATTLE | the band plays at its own funeral, kittens jump on the seven strings | strings bent by two waves on 88 lines, 9 kittens in 6 sizes, 4 screens, loudspeakers |

All four scenes make the console's full **60 pictures a second**. There are no words in them, only a bar that shows how far each one is. The music is a real recording,
played by the console's sample channel. Each scene always has the same steps, whatever the speed.

**Some figures flicker.** The console can show only 8 sprites in one line. That isn't a fault of the emulator.

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED SECONDS | How long the run took in the console's own time. A slow emulator doesn't change this number, but your watch then shows more. |
| YOUR SPEED | **Speed in per cent = 4193 / your measured seconds.** 41.9 seconds are 100 %. |
| NES FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number made from everything that moves. **Version 3 has to show `9203BAD7`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 3 has new scenes, so its numbers can't be compared with those of version 2.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

All these full runs were made on computers, gave the right SAME RUN CHECK, and showed 60 pictures a second in every scene:

- FCEUmm: RetroArch's official x86 and arm64 cores
- Nestopia, Mesen and QuickNES: RetroArch's official x86 cores

By calculation an Anbernic RG35XX SP needs about 9 % of one processor core for it. **Version 3 has not been run on a handheld yet.** Version 2 ran there at full speed, with the right
check number. Nobody has listened to version 3 yet, and it has not been run on a real console.

It is made for consoles with 60 pictures a second (America, Japan). At 50 (Europe) the seconds are wrong and lines are torn. The scenes change the picture between two
lines, counted in processor cycles. An emulator without exact timing shows torn lines there.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "NES Benchmark.nes"` on Ubuntu 24.04 with the packages `python3`, `python3-pil` and `python3-numpy`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from the newest release of the llvm-mos SDK (compiler commit 5421e27). With another version the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **From the compiler:** multiply and divide helpers of llvm-mos (compiler-rt), [Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
