# PurMark for Game and Watch, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game and Watch Benchmark.mgw](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/game-and-watch/Game%20and%20Watch%20Benchmark.mgw)** (90 MB, for the emulator gw-libretro, called Game & Watch in RetroArch)

No other file is needed. It is only for this one emulator.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **46 seconds** from the title page to the results.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **REAL FPS, LOWEST:** new pictures a second, by the real clock. 30 is full speed.
- **SPEED:** 100 % is full speed. The emulator's clock counts whole seconds only.
- **GAME FPS:** steps of the game in a second of the game's own time, always 60.
- **SAME RUN CHECK:** has to show `22DCF01F`, and "as it should be".

Compare only results of the same version, with the same settings of the emulator. It can't show pictures that the emulator leaves out.

## Where it was tested

In gw-libretro 1.6.3 on a computer (x86-64). Not on a handheld yet. Loading a saved state and "Restart" don't work with this emulator.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
Music: RIFFAGE by go-on-git-boy. The game isn't made or approved by Nintendo. Nothing of the emulator or its games is in the file.

## Versions

- **3:** the PurMark show of the Dreamcast. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
