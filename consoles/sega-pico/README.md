# Sega Pico Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sega Pico Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sega-pico/Sega%20Pico%20Benchmark.zip)** (for the Sega Pico)

Unpack it and start `Sega Pico Benchmark.bin`. No BIOS is needed. The pen isn't used.

It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds. Speed in per cent = 4207 / your measured seconds. SAME RUN CHECK has to be **C4B9B7E0**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## Where it runs

- A full run in PicoDrive (as a RetroArch core) on a computer gave the right number, with sound.
- **Genesis Plus GX plays it without any sound.** All its sound goes through the speech chip of the Pico, which that emulator doesn't copy. Compare results of emulators with sound only.
- **Version 2 has not been run on a handheld or on a real Sega Pico.**

Version 1 is in [version-1](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The license of the music and sounds is in the zip. The cartridge begins with the words "SEGA PICO", because emulators know the console by them. No logo or program was copied, and the game isn't made or approved by Sega.

- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
