# 32X Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download 32X Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/32x/32X%20Benchmark.zip)** (1213 KB, for a 32X)

Unpack it and start `32X Benchmark.32x`.

It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds. SAME RUN CHECK has to be **DF0A76C1**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## Where it runs

A full run in PicoDrive (as a RetroArch core) on a computer gave the right number. **Not run on a handheld or on a real 32X.** A real console probably won't start it: cartridges for it contain a start program by Sega, and this one has its own instead. It is made for consoles with 60 pictures a second (America, Japan).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The license of the music is in the zip. A few routines of GCC's libgcc are linked in, under the GPL 3 with the [GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which allows using them in programs with any license.

The head of the cartridge contains the words "SEGA 32X", by which emulators know the system. No logo or program was copied, and the game isn't made or approved by Sega.
