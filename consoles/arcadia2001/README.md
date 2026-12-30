# Arcadia 2001 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arcadia 2001 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/arcadia2001/Arcadia%202001%20Benchmark.bin)** (28 KB, for the Emerson Arcadia 2001)

It plays by itself, needs no button, and stays on its result page. No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds, with the emulator set to PAL or to NTSC.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| FPS, LOW | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 10. |
| SAME RUN CHECK | A number made from the picture memory. **Version 2 has to show `08CD86D6`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The console's screen is 16 signs wide and 26 high, in eight colors. The game builds the scenes from its big blocks. 10 times a second it loads what changes from the cartridge, and it gives each row its own colors on the way down.

## Where it runs

- Full runs on a computer gave the right number at full speed in RetroArch's AmiArcadia 4.60 (PAL and NTSC) and in MAME 0.264. In MAME the small figures move one picture of the screen earlier than the blocks. In a few spots a row shows a wrong color for a moment.
- On an Anbernic RG35XX SP (2026-12-29), AmiArcadia: right check number, full speed (50 pictures a second, none late), busiest processor core 29 %.
- Not run on a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band and pictures were made for this game. The letters are the console's own. No logo or program of the console's maker was copied, and the game isn't made or approved by the makers of the Arcadia 2001.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
