# CD-i Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download CD-i Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/cdi/CD-i%20Benchmark.zip)** (for the Philips CD-i)

Unpack it into a folder of its own and open `CD-i Benchmark.chd`. `cdimono1.zip` has to stay beside it, without unpacking it.

**About `cdimono1.zip`:** the emulator looks for the console's own start program under this name. Ours holds only our own program, without any part of the maker's. The emulator's log says that its sums are wrong. That is right.

- **If your system (BIOS) folder has a real `cdimono1.zip`, the emulator takes that one, and this game doesn't start.** Move the real one away for the test, and put it back afterwards.
- **Never replace a real one with ours.** Other CD-i games would stop working.

It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds. Speed in per cent = 4200 / your measured seconds. SAME RUN CHECK has to be **22DCF01F**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## Where it runs

- A full run in Philips CD-i 2015 (as a RetroArch core) on a computer gave the right number. It shows 15 to 20 pictures a second.
- SAME CDi and MAME 0.264 also gave the right number, but show only 5 to 18 pictures a second, because they count more of the real console's slowness. **Compare only results of the same emulator.**
- **Version 2 has not been run on a handheld or on a real CD-i.**

Version 1 is in [version-1](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The license of the music is in the zip. No library is linked in. The game isn't made or approved by Philips.

## Build

`python3 tools/engine/make_cdi.py FOLDER`, then `bash build_cdi.sh OUT` inside that folder.
