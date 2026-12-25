# TV Boy Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download tvboyn.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/tv-boy/tvboyn.zip)** (512 KB, for the TV Boy of NICS, a small Atari 2600 with built-in games, in MAME)

Don't unpack it. It takes the place of the console's one chip, so it has to keep the name `tvboyn.zip`. **If you have a real `tvboyn.zip`, keep it, and don't put ours in its place.** Put ours into MAME's rom folder and start `mame tvboyn`. MAME warns about wrong check sums and starts it all the same. No other game is in the file.

**It needs a new MAME:** 0.289 works, and 0.264 doesn't know this console.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 42 saucers and 3 ships over a striped land |
| RACE | a road, 4 cars, houses on the horizon |
| CROWD | 60 figures on ten floors |
| BATTLE | a maze and a robot |
| Sound | two voices of the console's own chip |

This is our [Atari 2600 Benchmark](../atari2600/), version 2, in the shape this console needs. It is for the kind with 60 pictures a second (`tvboyn`), not for the European ones.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| FPS | 60, 60, 60 and 6. These numbers are fixed. "LATE" appears if a picture wasn't done in time. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `21AD7F6F`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 (RetroArch's official x86 core) on a computer gave the right number.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with at most 86 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh tvboyn.zip` on Ubuntu 24.04 with cc65 and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by NICS or Atari.

No library is linked in.
