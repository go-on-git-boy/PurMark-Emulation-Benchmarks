# PDP-1 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PDP-1 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pdp1/PDP-1%20Benchmark.zip)** (7 KB, for the DEC PDP-1, a computer of 1959, with its round screen and a reader for paper tape)

Unpack the zip and start MAME 0.289 or newer in that folder:

```sh
mame pdp1 -ptap1 pdp1-benchmark.rim -autoboot_script "start in MAME.lua" -autoboot_delay 0
```

**The older MAME 0.264 crashes with every PDP-1.** No system file is needed. The script only presses the two switches that make the computer read the tape.

**The screen stays dark for about 20 seconds** while the computer reads the tape.

It plays by itself, needs no button, and stays on its result page. A run takes **about 66 seconds** at full speed, from the start to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, twelve stars |
| RACE | a bending road with posts, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors, in front of houses that pass by |
| BATTLE | a maze, a ray for each of 24 columns, four robots |

Everything is made of single dim points, as on the real screen. They glow on for a while, so moving things leave a trail, and the text pages flicker a little. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. The computer has no sound.

The option "Hardware multiply" has to stay off, as it is from the start.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS | **Fixed numbers, not measured in your run.** The computer has no clock, so we worked out each scene once: 8.0, 8.6, 6.9 and 5.9 pictures a second. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `5ACFA391`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 on two computers gave the right number. SIMH calculates the same number, but it has no screen.

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer. It has not been run on a real computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh pdp1-benchmark.rim` with gcc, python3 and pycparser from PyPI. This gives exactly the file in the download. The small compiler and the assembler in `source` are our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Digital Equipment.

No library is linked in.
