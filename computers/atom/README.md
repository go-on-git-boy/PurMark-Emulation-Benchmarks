# Acorn Atom Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Acorn Atom Benchmark.atm](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/atom/Acorn%20Atom%20Benchmark.atm)** (22 KB, a program for an Acorn Atom with 40 KB and the timer chip 6522)

**The emulator needs the computer's own system file (`abasic.ic20`, `afloat.ic21` and `dosrom.u15`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 24 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

Sound: one voice through the loudspeaker. Each scene lasts about 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- On a real Atom, load it from a disk or card reader with `*RUN`. It uses the memory from 0C00.
- The computer has no colours for its finest pictures, so two scenes are green and two are white.
- A real Atom would show specks in the picture, because the game doesn't wait for the pause between two pictures. MAME doesn't show them.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.6, 2, 2 and 2.6. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D36AD943`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame atom -quik "Acorn Atom Benchmark.atm"
```

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Acorn Atom Benchmark.atm"` on Ubuntu 24.04 with the packages cc65, python3 and python3-pil. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Acorn.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
