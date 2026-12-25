# TI-99/4A Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TI-99 4A Benchmark.rpk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ti99/TI-99%204A%20Benchmark.rpk)** (32 KB, a cartridge for MAME, for a TI-99/4A with the 32 KB memory expansion)

**The emulator needs the computer's own system file (`994a_rom_hb.u610` and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

Other emulators, and cartridges with a memory card, can use the same game as a plain file: **[TI-99 4A Benchmark8.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/ti99/TI-99%204A%20Benchmark8.bin)** (32 KB, type 378). This form was not run.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | 16 saucers with all 32 figures of the picture chip, land that comes nearer, hills that go by |
| RACE | a bending road in 48 pairs of lines, 12 cars and 12 trees |
| CROWD | 30 figures that run, jump and push on six floors |
| BATTLE | a maze with a ray for each of 32 columns, 20 rows high, 12 robots |

Sound: two voices and noise of the sound chip. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- Parts of figures flicker where more than four meet on a line: the picture chip shows no more.
- Without the memory expansion it doesn't run.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 15, 3.5, 20 and 5.4. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `F50C861C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame ti99_4a -ioport peb -ioport:peb:slot2 32kmem -cart "TI-99 4A Benchmark.rpk"
```

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "TI-99 4A Benchmark.rpk"` with Docker and python3. The compiler is gcc 4.4.0 with the TMS9900 patch 1.19 from the Docker image cmcureau/tms9900-gcc. Two builds on the computer
where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Texas Instruments.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
