# Jaguar Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Jaguar Benchmark.j64](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/jaguar/version-2/Jaguar%20Benchmark.j64)** (1 MB, NTSC)

It starts by itself, needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result screen.** The Jaguar has no clock that shows the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result screen](pictures.png)

*The result in this picture is from a computer, not from a handheld.*

## The result screen

| Name | Meaning |
|---|---|
| YOUR TIME FOR THE SCENES | A table that turns your measured time into speed and score. 42 seconds are 100 % speed and a score of 1000. For any other time: score = 42000 / seconds. |
| GAME FPS, LOWEST | Pictures a second in the console's own time. They show whether the emulated console keeps up (30 is the goal), **not the speed of the emulator**. |
| SAME RUN CHECK | A number made from the positions of everything that moves at the end of every scene. **Versions 1 and 2 have to show `8E2DBFA8`.** Another number means that the emulator calculated something differently. |
| RUN BEFORE, RUNS SO FAR | Whether the run before gave the same number, and how many runs there were. Kept in the cartridge's save memory. |

The scenes are the same in versions 1 and 2, so their scores can be compared.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on computers in Virtual Jaguar: RetroArch's official x86 core v3.16.0 972d654 with its default settings, and builds of the same commit for x86 and arm64. All full runs gave the right SAME RUN CHECK.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of the emulator, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack): 99 % speed with release 2, about 91 % with release 1. The check number was right.
- It doesn't have the start block of the console's maker. A real console refuses it, and so does an emulator that checks for it.

## Versions

- **2:** the picture is in the middle. The scenes are the same.
- **1:** first version.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
Everything was made for this game: the program, the assembler for the graphics and sound processors, pictures, models, sounds and
letters. No libraries are used, and nothing is added by the compiler.
