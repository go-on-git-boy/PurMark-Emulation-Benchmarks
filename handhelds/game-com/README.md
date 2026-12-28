# Game.com Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game.com Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/game-com/Game.com%20Benchmark.zip)** (234 KB, for Tiger's Game.com)

1. Unpack it and copy `Game.com Benchmark.tgc` to your Game.com games.
2. The emulator asks for the console's own program under the name `gamecom.zip` in its system folder. **If you have no real one, put our `gamecom.zip` there**, without unpacking it. It is a small start program of our own, without any part of the maker's, and it starts only this game.

**If you already have a `gamecom.zip` there, keep it and don't replace it.** The game should then be found in the console's own menu, but that is untested.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **46 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED % | **Speed in per cent = 4200 / your measured seconds.** |
| LOWEST FPS | The fewest pictures in one second of each scene, in the console's own time, **not the speed of the emulator**. They should be 30 in every scene. |
| CHECK | Made from everything the program tells the drawing chip. **Version 3 has to show `490AF92E`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version**, and with the same settings of the emulator. It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in RetroArch's official x86 core of Cub Spiele.Com 0.1.1, with our start program. No other emulator was tried.
- **Version 3 has not been run on a handheld yet**, nor on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. The start of the cartridge file holds the nine letters by which the console knows a cartridge. No logo or program of the console's maker was copied, and the game isn't made or approved by Tiger or Hasbro.

- **Music:** "RIFFAGE" by go-on-git-boy, played by the console's tone and noise channels, under the same license.
- **Sounds in CROWD:** a buzz made by the program, timed after [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).

No library is linked in.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
