# TI-99/4A Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TI-99 4A Benchmark.rpk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ti99/TI-99%204A%20Benchmark.rpk)** (32 KB, a cartridge for MAME, for a TI-99/4A with the 32 KB memory expansion)

**The emulator needs the computer's own system file (`994a_rom_hb.u610` and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

Other emulators, and cartridges with a memory card, can use the same game as a plain file: **[TI-99 4A Benchmark8.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ti99/TI-99%204A%20Benchmark8.bin)** (32 KB, type 378). This form was not run.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 15, 3.5, 20 and 5.4. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `F50C861C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame ti99_4a -ioport peb -ioport:peb:slot2 32kmem -cart "TI-99 4A Benchmark.rpk"
```

It runs in MAME. We haven't tried it on a handheld yet.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Texas Instruments.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
