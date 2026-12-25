# Champion 2711 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Champion 2711 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/champion-2711/Champion%202711%20Benchmark.zip)** (5 KB, for the Unisonic Champion 2711 (1978), a cartridge and our own start file)

Unpack the download, but not the zip in it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `unichamp.zip`, with a start program and letters of our own. The game needs these letters, so it probably doesn't work with the real file.

Put `unichamp.zip` into MAME's rom folder **only if you have no `unichamp.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from switching on to the result page.** The game has no clock, so it can't know how long a run took. At full speed it is 45.6 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Steps | What it loads |
|---|---|---|
| FLIGHT | 226 | Nine cards that fly and turn round at the edges, land that moves by below |
| RACE | 112 | A road with bends, drawn anew cell by cell at every step, three other cars, trees |
| CROWD | 133 | 78 cards that change their suit at every step, some come and some go |
| BATTLE | 255 | Two armies of twelve cards, nine shots. A hit card loses one point |
| Sound | | One voice with a melody and a low beat, the console has no more |

This console can only show letters and playing cards, so the cards are the aircraft, cars, people and soldiers. A thing can only move by whole places. The console has 256 bytes of memory for everything. Sound: one voice.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4560 / your measured seconds. 45.6 seconds are full speed. |
| GAME FPS | **Always the same: 22, 11, 13 and 25.** The console has no clock that a game could read, so these are fixed numbers. Only a watch shows the speed. |
| CHECK | A number made from the things that move. **Version 1 has to show `F297FF88`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 on a computer gave the right number. Start it with:

```sh
mame unichamp -cart "Champion 2711 Benchmark.bin"
```

It has not been run on a handheld or on a real console. MAME is too heavy for most handhelds. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` with python3 alone. The compiler for the console's processor is our own. This gives exactly the two files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Unisonic.

No library is linked in.
