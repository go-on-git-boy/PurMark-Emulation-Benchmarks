# Cassette Vision Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Cassette Vision Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/cassette-vision/Cassette%20Vision%20Benchmark.zip)** (6 KB, for the Epoch Cassette Vision of 1981)

Open the .zip as it is. If your player can't do that, unpack it and open the `.bin777` file. Keep the program (`.bin777`) and its pictures (`.ptn777`) in one folder with the same name.

It plays by itself, needs no button and no BIOS, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| FPS | Steps a second in the console's own time for FLIGHT, RACE, CROWD and BATTLE, **not the speed of the emulator**. All four should be 60. |
| The number under it | **Version 2 has to show `146C7A6D`**, and "SAME RUN". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number in RetroArch's PD777 core (1.01.01). We found no other emulator for this console.
- That core works through about four pictures at a time. In a player that doesn't wait for the display, the game can run about four times too fast.
- It gives its sound in a way that not every player supports ("audio callback"). Without it the game is silent.
- Sound and speed were measured in a copy of the core that we changed to hand out one picture at a time.
- The original core may be too slow on an Anbernic RG35XX SP. The run there below used our [faster core](https://github.com/go-on-git-boy/h700-core-pack).
- On an Anbernic RG35XX SP (2026-12-29), our faster PD777 core: right check number, full speed (59.5 pictures a second, none late), busiest processor core 20 %.
- Not run on a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Epoch.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.

No library is linked in.
