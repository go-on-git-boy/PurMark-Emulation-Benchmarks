# PSP Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PSP Benchmark.iso](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/psp/PSP%20Benchmark.iso)** (176 KB)

It starts by itself, needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page
to the results.

![The title page, the four scenes and the result screen](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

<details>
<summary><b>New in version 3</b></summary>

The one run is heavier again, because version 2 ran at 98 to 99 % speed on an Anbernic RG35XX SP. There are no levels to choose. **Results of
versions 1 and 2 can't be compared.**

- Skeletons in every scene: moving poses of many bones, calculated on the console's vector unit, as games do for their figures.
- Shadows: everything is drawn once more as the sun sees it, and that picture is laid over the ground.
- CROWD: flags that wave in the wind, every point held by springs.
- EFFECTS: a sheet of lava made of curved surfaces.

</details>

## The scenes

Each scene is always 600 steps of the game with one picture each, made for 60 pictures a second, whatever the speed. After them
the scene stands still for half a second.

| Scene | What it loads |
|---|---|
| WORLD | a landscape of 128 x 128 fields seen 96 units far, up to 1,400 trees drawn one by one with cut-out leaves, shadows of the trees, water, 8 figures with weighted vertices, 130 skeletons |
| CROWD | 38 jointed figures with weighted vertices that chase and hit each other and throw shadows, waving flags worked out 16 times a step, 160 skeletons |
| EFFECTS | large see-through flames over each other with moving palettes, 2,400 glowing sparks in many small lists, a sheet of lava, the picture used again as a texture for a glow in several steps, 60 skeletons |
| LOGIC | 540 balls that collide with each other and throw shadows, pictures unpacked while the scene runs, 190 skeletons |

In all scenes, figures look for their way over a grid (whole-number calculations and memory), and 28 voices of packed sound with
echo play through the console's own sound library.

## The result screen

| Name | Meaning |
|---|---|
| REAL FPS | Pictures a second of real time. The game writes a small file to the memory stick and reads its date, which emulators take from the device. So it stays right when the emulator is slow. |
| LOWEST | The fewest pictures a second in one step of that date (2 seconds). |
| SPEED | How fast the console's own time went. 100 % is a real console. |
| GAME FPS | Pictures a second in the console's time. 60.0, unless the emulated console itself is too slow for the scene. |
| SCORE | 1000 x the geometric mean of REAL FPS / 60 over the four scenes. 1000 is full speed. Clearly more is only possible without the emulator's speed limit. |
| LAST TIME, BEST SCORE | Kept on the memory stick in `PSP/SAVEDATA/BNCH00001`, and also shown on the title page of the next run. |
| SAME RUN CHECK | A number made from the positions of all figures, balls and sparks at the end of every scene. **Version 3 has to show `9D6FDA2F`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | The file dates don't move. Then only GAME FPS is known, so time the run with a watch. |

**The file date moves in steps of 2 seconds, so REAL FPS can be a few percent off in each scene.** To compare emulators that are
close to each other, do several runs.

The scenes stay the same within a version, so compare only results of the same version.

It can't show pictures that the emulator leaves out, or how much speed is to spare while the speed limit is on.

## Where it runs

- Run on computers in PPSSPP (RetroArch's PSP core), as x86 and arm64 programs, the second one with our faster core from the
  [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). All full runs gave the right SAME RUN CHECK.
- **Version 3 has not been run on a handheld yet.** By calculation the emulator needs 92 to 120 % of one processor core of an Anbernic RG35XX SP, with our
  faster core, and 26 to 41 % of another one. So it is probably below full speed there.
- Version 2 scored 983 on that handheld with our faster core, 98 to 99 % speed in every scene.
- The emulated console is 72 to 84 % busy with it. A real PSP may be slower than that. Nobody has listened to the sound yet.
- Use the .iso. PPSSPP treats a bare .elf or .pbp as home-made software and then also imitates the console's second processor,
  which makes everything slower than in a normal game.
- The program isn't signed, so a real PSP would only start it with custom firmware. That has not been tried.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12.4.0), `binutils-mipsel-linux-gnu` and
`python3`. This gives exactly the file above. `bash source/build.sh test.iso -DPART=2` repeats one scene (0 to 3) without an end,
for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed. The program, disc image, pictures, models, sounds and letters were all made for this game. No libraries are used,
and nothing from the PSP development kits.
