# ScummVM Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ScummVM Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/scummvm/ScummVM%20Engine%20Benchmark.zip)** (170 KB, for ScummVM)

Unpack it into a folder of its own and open `samnmax.000`. Don't rename the two files.

**About the file names:** this is our own game for the SCUMM engine. ScummVM knows games only by the names of their files, and this engine needs one of the names it knows.
That is why the files are called like those of "Sam & Max Hit the Road", and why ScummVM shows that name and reports an unknown version. **Nothing of that game is in the
files.** Don't put them into the folder of the real game.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**No watch is needed:** the game measures its own time.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is heavier than in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

60 pictures a second instead of 30, the most this engine can give; every figure moves, and the screen is worked out, twice as often. The number of figures was already the most the engine allows.

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land that scrolls 4 points a picture, with towers and trees in front; own ship, 15 ships and saucers (8 of them change size), 8 shots, 5 explosions |
| RACE | a road that moves by changing colours; 10 cars and 19 trees and lamps that grow while they come nearer |
| CROWD | a square with 28 figures that find their way over seven floor areas, walk and talk, lamps in front |
| BATTLE | a hall with 10 robots, 6 figures, 8 balls, 5 explosions, gates that open, shaking screen, changing light |

Each scene has 630 pictures, 60 a second, about five times as many as most games of this engine. No picture is left out: a processor that is too slow makes the run
longer.

BATTLE changes the light of the whole screen, the text line below it too.

## The result page

- **CHECK NUMBER:** made from the places of all figures in all 2,520 pictures. **Version 2 has to show `16116`.** Another number means that the engine calculated
  something differently.
- **SECONDS, SPEED:** real time for all four scenes together. The tune is the clock, because it goes on by itself when pictures are late. If ScummVM is set to "no music",
  the time is left out.
- **PICTURES A SECOND:** 60 at full speed.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of ScummVM (December 2026) on a computer gave the right number. It showed 42.1 seconds and 100 %. The official arm64 core did so too, on a computer.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.3 seconds from the first scene to the result page, full speed is 42, in ScummVM. Nobody has listened to it there.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUT` on Ubuntu 24.04 with python3, numpy (2.5.3), git, make, gcc, bison and libfreetype-dev. It fetches and builds the tool ScummC. We haven't
checked that a build on another computer gives exactly the same files.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the owners of SCUMM
or of Sam & Max.

[ScummC](https://github.com/jamesu/scummc) (GPL) is only a tool that puts the game into the engine's format. Nothing of it is in the files.
