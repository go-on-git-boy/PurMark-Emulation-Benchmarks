# Pokemon mini Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Pokemon mini Benchmark.min](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pokemon-mini/Pokemon%20mini%20Benchmark.min)** (512 KB, for the Pokémon mini)

It plays by itself, needs no button and no BIOS file, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it takes 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| (your watch) | 42.0 seconds are 100 %. The result page doesn't show this. **Speed in per cent = 4200 / your measured seconds.** |
| LOWEST FPS | The fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 36 in every scene. Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from the pictures the game calculates. **Version 3 has to show `DA78E32F`** and RIGHT. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run on a computer gave the right CHECK in the official PokeMini libretro core for x86, with the free BIOS built into the emulator. No other emulator was tried. **With the console's own BIOS file it is untested**, and that may refuse the game, because the word it looks for in a cartridge is left out.

**This version has not been run on a handheld yet**, nor on a real console.

Leave the core's LCD mode at its standard setting: the game's grey is made of two pictures in turn, and other settings can show it as flicker.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, pictures, letters and sounds were made for this game. No logo or program of the console's maker was copied, and the
game isn't made or approved by Nintendo or The Pokémon Company.

- **Music:** "RIFFAGE" by go-on-git-boy, played as single notes by the console's beeper, under the same license.

No library and nobody else's code is in the game.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).
