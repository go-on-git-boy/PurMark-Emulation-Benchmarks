# Heathkit H8 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Heathkit H8 Benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/h8/Heathkit%20H8%20Benchmark.bin)** (9 KB, a program for a Heathkit H8 with 16 KB, the serial card H8-5 and a terminal H19)

**The emulator needs the computer's own system file (2708_444-13_pam8.rom, and four files of the terminal), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

Sound: only the bell of the terminal at the beginning of each scene. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **The start line needs a small script of ours:** [start in MAME.lua](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/h8/start%20in%20MAME.lua). Save it in the same folder as the game and start MAME in that folder. It puts the game into the memory and starts it.
- **It needs MAME 0.289 or newer.** Older versions have no serial card for the H8.
- **The picture goes in letters over a serial line to a terminal** of 80 by 24 letters, at 9600 bits a second. The game uses the control signs of the Heathkit terminal H19.
- The game switches the serial card from 600 to 9600 bits a second. That is untested on a real card.
- There is no tape. The file belongs at address 2200 (hex) and starts there.
- The picture is made of 64 by 48 blocks. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 1.5, 1.2, 1.7 and 0.8. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `7315C137`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame h8 -p9 h_8_5 -p3 wh_8_64 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

It runs in MAME. That emulator is too heavy for most handhelds, and an Anbernic RG35XX SP has no emulator for this computer.

It has not been run in another emulator, or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`Z88DK=FOLDER bash source/build.sh "Heathkit H8 Benchmark.bin"` with python3 and z88dk 2.4. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Heathkit.

Parts by others that are linked into it:

- the small counting routines of [z88dk](https://github.com/z88dk/z88dk), under the [Clarified Artistic License](https://github.com/z88dk/z88dk/blob/master/LICENSE)
