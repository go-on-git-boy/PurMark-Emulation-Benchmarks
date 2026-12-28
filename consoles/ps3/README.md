# PlayStation 3 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS3 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/ps3/PS3%20Benchmark.zip)** (1677 KB, for a PlayStation 3)

Unpack it.

- **RPCS3 with the console's system software installed:** just open `PS3 Benchmark.elf`. This way is untested. **Don't copy our file over the real `liblv2.sprx`.**
- **RetroArch with the core RPCS3, without that software:** make the folder `rpcs3/dev_flash/sys/external` in RetroArch's system folder, copy our `start-files/liblv2.sprx` into it, and open the game. Our computer check used the core's OpenGL renderer option. The file is one line of text. RPCS3 only looks if a file with this name is there. Delete it before you install the real software.

It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds. SAME RUN CHECK has to be **DF72F8B4**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## Where it runs

A full run in RPCS3 (as a RetroArch core) on a computer gave the right number. **Not run on a handheld or on a real PlayStation 3.**

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The licenses of the music and the libraries are in the zip.
