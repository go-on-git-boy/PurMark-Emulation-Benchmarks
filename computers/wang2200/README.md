# Wang 2200 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Wang 2200 Benchmark.wvd](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/wang2200/Wang%202200%20Benchmark.wvd)** (320 KB, a disk for a Wang 2200MVP-C with 64 KB and a terminal 2236)

It runs in the emulator [WangEmu](https://github.com/jtbattle/wangemu). No other file is needed: the disk takes the place of the maker's BASIC, and nothing of Wang's is on it.

1. Under Configure > Configure System choose the CPU 2200MVP-C, 64 KB, a terminal card 2236 MXD at address 000 and a disk controller 6541 at 310, and no other cards.
2. Under Disk > Drive F/310: Insert, choose the file.
3. Choose CPU > Reset CPU.
4. **Press Escape when the computer asks `KEY SF'?`.** That is special function key 0, the computer's own way to start any system disk. After that the game needs no key.

The 2200B, 2200T and 2200VP can't run it.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | lines on the ground that run together at the horizon, hills, stars, an aeroplane |
| RACE | a bending road drawn line by line, hills, three cars and your own |
| CROWD | 12 figures that run and shoot on two floors |
| BATTLE | a corridor of 16 columns, two robots |

Sound: the terminal's bell, in a rhythm. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

It is a smaller game than the ones for other computers. The picture has 128 by 32 points, made of the terminal's block signs. On a real computer the clock may differ, and then the run is longer or shorter.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| Numbers beside the scenes | Pictures a second in the computer's own time, **not the speed of the emulator**. Full speed shows 4.6, 3.7, 3.3 and 5.2. |
| OK, with a number | A number made from everything that moves. **Version 1 has to show `BA769285`** and "OK". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in WangEmu on two computers gave the right number. We built it on Linux from its source, with small repairs to the build.

MAME has no Wang 2200, and an Anbernic RG35XX SP has no emulator for it. It has not been run on a real computer. **Nobody has heard its bell yet.**

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Wang 2200 Benchmark.wvd"` with python3. This gives exactly the file above. Our own small program in `source/tiny` turns the game into the processor's code.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Wang.

No library is linked in.
