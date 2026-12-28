# Atari 7800 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 7800 Benchmark.a78](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/atari7800/Atari%207800%20Benchmark.a78)** (512 KB, for the Atari 7800)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its scenes, figures, camera, colors, order and timing, drawn as clean pixel art, at 60 pictures a second in every scene (version 2: 12 to 30).

It plays by itself, needs no button and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.**
The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 41.9 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens | What it loads |
|---|---|---|
| FLIGHT | a chain of cats, each out of the mouth of the one below | heads and necks up to half a screen wide, sky and loudspeakers in strips that move by themselves |
| RACE | every car is driven by a smaller car, on a tongue between teeth | stacks of cars, a moving road, the eye, the finish line |
| CROWD | the microphone tells the jokes, its stand is the comedian | a wall with light, curtains, an audience that opens its eyes |
| BATTLE | the band plays at its own funeral, kittens hang on the strings | up to 26 things in one strip of 16 lines: 8 kittens, strings, players, eyes |

There are no words in the scenes, only a bar that shows how far each one is. Each scene always has the same steps, whatever the speed.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- The camera stands still. Land, loudspeakers and road move as loops.
- Few colors at a time, so large areas have one flat color.
- Nothing is see-through: no mist, no smoke.
- No shadows under the cars, and fewer sparks.
- The players in BATTLE have two poses each.
- **The music is the same song played as notes** by the sound chip, not the recording.

</details>

## The result page

| Name | Meaning |
|---|---|
| SPEED | **Speed in per cent = 4193 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN CHECK | A number that shows whether every run is the same. **Version 3 has to show `22DCF01F`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** Version 3 has new scenes, so its numbers can't be compared with those of older versions.

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number and 60 pictures a second in ProSystem (x86 and arm64). No other emulator was tried.
- By calculation an Anbernic RG35XX SP needs 26 to 33 % of one processor core for it.
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 60 pictures a second. Version 2 ran on an Anbernic RG35XX SP at full speed, with the right check number.
- The cartridge has 32 KB of RAM and a POKEY sound chip at $0450. The head of the file says so.
- The file has no signature of the console's maker. An unchanged American console refuses it or runs it as a 2600 game.
- Nobody has listened to it yet, and it has not been run on a real console.

<details>
<summary><b>Build</b></summary>

`PALETTE=/path/to/Palette.c LLVM_MOS=/path/to/llvm-mos bash source/a78/all.sh "Atari 7800 Benchmark.a78"` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy`, `python3-scipy` and `python3-pil`, in about 4 minutes.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK (commit 5421e27). `PALETTE` is the file `core/Palette.c` of [ProSystem](https://github.com/libretro/prosystem-libretro). Only its list of colors is read.
The pictures are calculated anew, and that depends on the processor. On our second computer the file differed in 5 of its 524,416 bytes.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Atari.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
