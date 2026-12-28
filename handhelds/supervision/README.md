# Supervision Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Supervision Benchmark.sv](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/supervision/Supervision%20Benchmark.sv)** (512 KB, for the Watara Supervision)

It plays by itself, needs no button and no BIOS, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. It is a cartridge of the large MAGNUM kind: an emulator that only knows cartridges up to 128 KB can't run it.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it takes 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED % = 4200/SECONDS | **Speed in per cent = 4200 / your measured seconds.** A slow emulator makes your watch show more. |
| FPS, LOWEST | Pictures a second in the console's own time, and the lowest rate over fifteen pictures, **not the speed of the emulator**. They should be 12.0, 15.0, 15.0 and 12.0 (lowest 12, 15, 15, 12). Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from the pictures that the console composes. **Version 3 has to show `8A707820`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

A full run on a computer in the core Potator (commit 227c5f6) gave the right CHECK.

It has not been run on a handheld or on a real console yet.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tables were made for our games. No logo or program of the console's maker was copied, and the
game isn't made or approved by Watara.

Music: RIFFAGE by go-on-git-boy. The farts in CROWD: "Gastric Distress" by LFA, https://opengameart.org/content/gastric-distress, CC0 1.0 (public domain).

No library is linked in.
