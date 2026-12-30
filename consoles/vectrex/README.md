# Vectrex Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Vectrex Benchmark.vec](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/vectrex/Vectrex%20Benchmark.vec)** (32 KB, for the Vectrex)

**It says "© GCE 1983" at the start, but GCE didn't make it.** The console starts only cartridges that contain this line. It is the only text of the maker in the file, and it isn't true for this game: that was made in 2026 and has the license below.

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. The console's own title comes before that, for about 13 seconds.

No system file is needed: the emulator has the console's start program built in.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FLIGHT, RACE, CROWD, BATTLE:** fixed numbers, the pictures a second the game makes. "--" means a picture was late.
- **Check number:** made from everything that moves. **Version 3 has to show `EAA1D1A8`**, and "as it should be". Another number means that the emulator calculated something differently.

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs in VecX 1.2 on a computer, on x86 and on emulated ARM, gave the right check number.
- Version 3 has not been run on a handheld or on a real console yet.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band and pictures were made for this game. The letters on the title and result pages are the console's own, from its start program, which isn't in the file. No logo of the console's maker is in it, and the game isn't made or approved by the owners of the Vectrex.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** pitch and loudness taken from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).

No library is linked in. The compiler and assembler in `source` were made for these games too.
