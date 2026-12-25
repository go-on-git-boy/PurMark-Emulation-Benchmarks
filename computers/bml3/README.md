# Basic Master Level 3 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Basic Master Level 3 Benchmark.mot](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/bml3/Basic%20Master%20Level%203%20Benchmark.mot)** (51 KB, a program for a Hitachi Basic Master Level 3 (MB-6890 or later) with 60 KB and a colour monitor)

**The emulator needs the computer's own system file (598 p16611.ic3, font.rom and others), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, six craft that turn, clouds |
| RACE | a bending road, hills, cars and trees in four sizes |
| CROWD | 48 figures that run, jump and push on floors |
| BATTLE | a maze, a ray for each strip of the picture, robots and their shots |

Sound: one voice from the loudspeaker. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **MAME can't load this file by itself**, so there is a small script of ours for it: [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/bml3/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. The script puts the game into the memory and starts it. The game is a list of bytes with their addresses (Motorola S records) and starts at address 4440 (hex), for emulators that can load such a list. There is no tape or disk, because we found no public description of its form.
- **It needs an older MAME such as 0.264.** In 0.289 the computer's own programs always cover the memory above A000, so the game can't run.
- Every line of points has one colour on black. The better colours of the Mark 5 aren't used.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.6, 2.5, 3.0 and 2.0. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `4AF92273`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame bml3 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Basic Master Level 3 Benchmark.mot"` on Ubuntu 24.04 with gcc, python3, Pillow, pycparser and [6809tools](https://github.com/8bitworkshop/6809tools) (CMOC 0.1.67 and lwtools, commit `1ff9f4c`). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Hitachi.
