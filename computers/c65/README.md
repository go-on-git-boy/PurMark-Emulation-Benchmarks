# C65 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download C65 Benchmark.prg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/c65/C65%20Benchmark.prg)** (26 KB, for a Commodore 65, in its own mode)

**The emulator needs the computer's own system file (`910111.bin` to `911001.bin`), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom`), which does nothing but start the game. **It is untested with the real file.**

On the computer it is LOAD and RUN. MAME's Commodore 65 has no disk drive yet, so there the program has to be put into the memory at address 2001 (hexadecimal). That is how we ran it. **Loading it the normal way is untested.**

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

Sound: two voices, a bass and noise, on both sound chips. It uses the picture of 320 by 200 points that the C64 has too, with colours of the 4096, because MAME doesn't draw the special pictures of the Commodore 65 yet.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

With 50 pictures a second every fifth tick counts twice, so that a run takes the same time. That is untested.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 8.5, 7.5, 7.5 and 8.5. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C6FC6A49`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 (`c65`) on a computer gave the right number.

It has not been run in another emulator, or on a real computer. An Anbernic RG35XX SP has no emulator for this computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "C65 Benchmark.prg"` on Ubuntu 24.04 with cc65, python3 and Pillow. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Commodore.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
