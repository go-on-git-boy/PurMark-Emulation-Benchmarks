# Tomy Tutor Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Tomy Tutor Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/tutor/Tomy%20Tutor%20Benchmark.bin)** (16 KB, a cartridge for a Tomy Tutor (Pyuta) with 60 pictures a second)

**MAME needs the computer's own system files (`tutor1.bin` and `tutor2.bin`), which are copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real files.** There you should have to choose the cartridge in the menu.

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

The computer has only 256 bytes of memory for programs, so the game keeps the places of all figures in the memory of the picture chip. Parts of figures flicker where more than four meet on a line: the picture chip shows no more. Sound: two voices and noise.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 15, 4, 20 and 10. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `60C8DED0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame tutor -cart "Tomy Tutor Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, **but too slow:** 53.0 seconds from the first scene to the result page, full speed is 42. That is 79 % speed, with 99 % of one processor core on average, in MAME.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Tomy Tutor Benchmark.bin"` with Docker and python3. The compiler is gcc 4.4.0 with the TMS9900 patch 1.19 from the Docker image cmcureau/tms9900-gcc. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Tomy.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
