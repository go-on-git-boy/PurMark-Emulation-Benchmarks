# PSP Benchmark, version 2

**[Download PSP Benchmark.iso](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/handhelds/psp/PSP%20Benchmark.iso)** (156 KB)

It starts by itself, needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page
to the results.

![The title page, the four scenes and the result screen](pictures.png)

*The numbers in this picture are from a busy computer, not from a handheld.*

## New in version 2

The one run is about twice as heavy as in version 1, which ran at full speed on an Anbernic RG35XX SP. There are no levels to choose. **Results of
version 1 can't be compared.**

- The view reaches twice as far, and the pictures of ground, trees, sky, skin and fire have four times the points.
- WORLD: up to 1,400 trees instead of 220, 8 figures instead of 4.
- CROWD: 40 figures instead of 20, 300 trees instead of 40.
- EFFECTS: 56 flames instead of 28, 2,400 sparks instead of 1,200, 300 trees.
- LOGIC: 600 balls instead of 300, 300 trees instead of 30.

## The scenes

Each scene is always 600 steps of the game with one picture each, made for 60 pictures a second, whatever the speed. After them
the scene stands still for half a second.

| Scene | What it loads |
|---|---|
| WORLD | a landscape of 128 x 128 fields seen 96 units far, up to 1,400 trees drawn one by one with cut-out leaves (about 1,900 draws a picture), water, 8 figures with weighted vertices |
| CROWD | 40 jointed figures with weighted vertices that chase and hit each other, matrices on the vector unit, 300 trees |
| EFFECTS | 56 large see-through flames over each other with moving palettes, 2,400 glowing sparks in many small lists, the picture used again as a texture for a glow in four steps, 300 trees |
| LOGIC | 600 balls that collide with each other, pictures unpacked while the scene runs, 300 trees |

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
| SAME RUN CHECK | A number made from the positions of all figures, balls and sparks at the end of every scene. **Version 2 has to show `CDA7AD13`.** Another number means that the emulator calculated something differently. |
| NO CLOCK | The file dates don't move. Then only GAME FPS is known, so time the run with a watch. |

**The file date moves in steps of 2 seconds, so REAL FPS can be a few percent off in each scene.** To compare emulators that are
close to each other, do several runs.

The scenes stay the same within a version, so compare only results of the same version.

It can't show pictures that the emulator leaves out, or how much speed is to spare while the speed limit is on.

## Where it runs

- Run on computers in PPSSPP (RetroArch's PSP core): the official x86 build of 2026-12-24 with its default settings, and builds of commit
  facf1f40 for x86 and arm64. All full runs gave the right SAME RUN CHECK.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of PPSSPP, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack): score 983, and the right check number.
  Every scene runs there at 98 to 99 % speed. An older build scored 851, with WORLD at 58 %.
- The emulated console is 80 to 90 % busy with it. A real PSP may be slower than that at the many see-through flames.
- Use the .iso. PPSSPP treats a bare .elf or .pbp as home-made software and then also imitates the console's second processor,
  which makes everything slower than in a normal game.
- The program isn't signed, so a real PSP would only start it with custom firmware. That has not been tried.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12.4.0), `binutils-mipsel-linux-gnu` and
`python3`. This gives exactly the file above. `bash source/build.sh test.iso -DPART=2` repeats one scene (0 to 3) without an end,
for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed. The program, disc image, pictures, models, sounds and letters were all made for this game. No libraries are used,
and nothing from the PSP development kits.
