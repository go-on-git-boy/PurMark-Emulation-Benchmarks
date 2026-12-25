# Heathkit H11 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Heathkit H11 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/h11/Heathkit%20H11%20Benchmark.zip)** (8 KB, for a Heathkit H11, a PDP-11/03 as a kit, with 16 KB and a terminal)

Unpack the zip and start it in that folder in the emulator [SIMH](https://github.com/simh/simh):

```sh
pdp11 h11.ini
```

No system file is needed. The terminal window needs at least 80 by 24 letters.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

Sound: only the bell of the terminal at the beginning of each scene. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are about what the original computer can draw. They don't mean that the emulator is slow.** SIMH runs faster than the real computer, so the game keeps to a pace that we worked out from 170,000 instructions a second and a line of 9600 bits a second.

The picture is made of 64 by 48 blocks in ordinary letters. It is the smaller game that we also made for the ZX81.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second, and the fewest in one second, by the emulated computer's clock. SIMH keeps that clock at real time. Full speed shows 1.3, 1.0, 1.1 and 0.8, and an emulator that is too slow shows less. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `28C5FD28`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in SIMH 3.8-1 on two computers gave the right number, and one in SIMH 3.12-2. The game should also run on other PDP-11 computers that know the order MTPS, such as the 11/23 and 11/34, untested.

MAME can't run it. An Anbernic RG35XX SP has no emulator for this computer. It has not been run on a real computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh heathkit-h11-benchmark.lda` with gcc, python3 and pycparser from PyPI. This gives exactly the file in the download. The small compiler and the assembler in `source` are our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Heathkit or Digital Equipment.

No library is linked in.
