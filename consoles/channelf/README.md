# Channel F Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Channel F Benchmark.chf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/channelf/Channel%20F%20Benchmark.chf)** (55 KB, for the Fairchild Channel F)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed: the emulator has its own replacement built in, and the game ran with that. It is untested with the original start programs.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- It shows no pictures a second, because the console has no clock that a game could read.
- **Check number:** made from everything that moves. **Version 2 has to show `A0B105AA`**, and "as it should be". Another number means that the emulator calculated something differently.

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs in FreeChaF 1.0 on a computer, on x86 and on emulated ARM, gave the right check number.
- Version 2 has not been run on a handheld or on a real console yet. Its cartridge is much bigger than the ones sold for the console.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the Channel F.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** the times of the farts are taken from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).

No library is linked in. The compiler and assembler in `source` were made for these games too.
