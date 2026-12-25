# Super Cassette Vision Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Super Cassette Vision Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/super-cassette-vision/Super%20Cassette%20Vision%20Benchmark.zip)** (17 KB, a cartridge for the Epoch Super Cassette Vision, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `scv.zip`, which does nothing but start our game.

- **RetroArch, EmuSCV:** open the `.cart` file. Unpack `upd7801g.s01` from `scv.zip` into the system folder and set the core option "Check BIOS" to NO. If you have a real `upd7801g.s01`, keep it.
- **MAME:** `mame scv -cart "Super Cassette Vision Benchmark.bin"`, with `scv.zip` in the rom folder. MAME 0.289 plays no sound with our start file, 0.264 does.

**Put it into MAME's rom folder only if you have no `scv.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Up to 128 things at once, all the picture chip has: birds, saucers, rocks, shots, stars, over a landscape in five strips that move at their own speeds, and explosions |
| RACE | A road of 14 rows drawn anew each time, cars and trees in ten sizes, sorted by distance, posts on both sides |
| CROWD | Runners who jump, duck and climb on five floors in ten colours, up to 128 things, over water |
| BATTLE | A maze seen from inside, by one ray for each of the 24 columns, with smoothed edges, robots and shots |
| Sound | A tune of 32 steps with drums on the console's sound chip |

Up to 128 things are on the screen at once, which is all the picture chip has. The console has no second picture to draw on, so the road and the walls change while they are shown.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4200 / your measured seconds. 42 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 20, 12, 20 and 12. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8963B495`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of EmuSCV (0.15) and in MAME 0.289 and 0.264.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: full speed, with at most 16 % of one processor core, in the core EmuSCV. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=scv.zip bash source/build.sh "Super Cassette Vision Benchmark.bin"` with python3 alone. It writes the `.cart` file too. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Epoch.

No library is linked in.
