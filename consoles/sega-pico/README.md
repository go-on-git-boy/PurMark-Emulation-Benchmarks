# Sega Pico Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Sega Pico Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sega-pico/Sega%20Pico%20Benchmark.bin)** (1.0 MB, a cartridge for the Sega Pico)

No BIOS is needed. The pen isn't used.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT, 60 pictures a second | land in perspective, calculated point by point by the processor (160 x 80 points), clouds at three speeds, 11 ships and saucers that turn, 16 flakes |
| RACE, 30 | a road bent anew on every line with an interrupt before each line, 15 cars and 45 trees |
| CROWD, 60 | 62 figures that run, jump and push each other, crystals, two beams of light |
| BATTLE, 12 | a maze with textured walls, 152 columns, 20 robots, 28 sparks |
| Sound | three tones and noise, and an ADPCM stream of drums and chords that fills the Pico's speech chip all the time |

Sound: three tones and noise, and a stream of drums and chords that fills the speech chip all the time. The game is made from our Genesis Benchmark, version 2. The console has no sound processor and no FM chip, so the main processor makes the sound, and there
are a few things less.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4208 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 30, 60 (59.9 is right too) and 12. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `83A7C35A`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of PicoDrive, and in the official cores of Genesis Plus GX and BlastEm. Genesis Plus GX leaves out the drums and chords.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.2 seconds from the first scene to the result page instead of 42, with at most 31 % of one processor core, in the core PicoDrive. In CROWD the name of the scene showed only its last letter. It has not been run on a real Sega Pico. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Sega Pico Benchmark.bin"` on Ubuntu 24.04 with gcc-m68k-linux-gnu (13), python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, sounds and tune were all made for our benchmark games. The cartridge begins with the words "SEGA PICO", because emulators know the console by them. No logo or program was copied, and the game isn't made or approved by Sega.

No library is linked in.
