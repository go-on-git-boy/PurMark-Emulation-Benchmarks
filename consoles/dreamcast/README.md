# Dreamcast Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Dreamcast Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/dreamcast/Dreamcast%20Benchmark.zip)** (unpacked 3.6 MB, NTSC, 640x480)

Unpack it, copy the folder `Dreamcast Benchmark` to your Dreamcast games and open `Dreamcast Benchmark.gdi`. The three track files have to stay next to it. No BIOS is needed in Flycast.

It starts by itself, needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Before the title page the screen is dark for a moment while the pictures are calculated.

![The title, the four scenes and the result page](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

## The result page

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game asks the memory card (VMU) for its clock, which emulators take from the device. So it stays right when the emulator is slow. |
| LOWEST | The fewest pictures in one real second. |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow or was slowed down by the emulator. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. **1000 is full speed.** |
| LAST TIME, BEST SCORE | Kept on the memory card as a normal save file of 2 blocks ("DC BENCHMARK"). Nothing else on the card is changed. Results of version 2 in that file are replaced. |
| SAME RUN CHECK | A number made from everything that moves by the game's rules. **Version 3 has to show `D4CAB48B`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | There is no memory card in any controller. Then only GAME FPS is known and nothing is kept, so time the run with a watch. |

**Compare only results of the same version.**

If GAME FPS is below 60, look at Flycast's option "auto SH4 clock". It is on by default and slows the console's processor down when the device is too slow. Then a scene takes longer, and the music waits in silence for the next one.

**Changed on 2026-12-29:** a setting on the last triangle of each shadow was missing, so Flycast drew extra dark wedges that a real console very likely would not. They are gone. The version number, the check number and the amount drawn stay the same.

## Where it runs

- Run so far only on computers, in Flycast: RetroArch's official x86 core, and an arm64 build with "auto SH4 clock" off. Every run gave the right SAME RUN CHECK and 60.0 GAME FPS in all scenes.
- **Version 3 ran on an Anbernic RG35XX SP** (before the shadow change) on 2026-12-28 with our faster core: score 993 of 1000 (mean of three runs), 59 to 60 pictures a second, with the right check number. The original core scored 806.
- About one in 30 cold starts of Flycast for x86 stopped before the title page. Starting again helps.
- A real console would only start it from a device that reads .gdi images. That has not been tried.
- A program compared the sound with the recording.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start code, disc image, cats, stage, pictures and letters were made for this game.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **The microphone's voice:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks:** [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

The compiler adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result). The disc header carries the two
short identification texts that the console asks for. It has no logo and no code of the console's maker.
