# Emulator benchmark ROMs

Self-made games that measure how fast an emulator runs. Each one plays by itself, the same way on every run, counts its own
frames and shows the results on its own screen. So you can compare emulators, settings, firmwares and devices without any other
tool. They work with any emulator for the system that can load them.

All of them are free to use, share and change. **They contain no parts of commercial games and no BIOS files.**

| System | Game | What it loads | Time |
|---|---|---|---|
| Nintendo 64 | [N64 Benchmark](n64/) ([download](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/n64/N64%20Benchmark.z64)) | landscape, many figures, see-through effects, four views at once, 24 voices of sound | 46 seconds |
| PSP | [PSP Benchmark](psp/) ([download](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/psp/PSP%20Benchmark.iso)) | landscape, many figures, see-through effects, colliding balls, 28 voices of sound | 46 seconds |

One for the Dreamcast is being finished.

## How to run a benchmark

1. Download the game, copy it to the folder of its system, and start it. Don't press anything.
2. Wait until the results appear, and take a photo or a screenshot of them.
3. For a comparison, change only one thing at a time and run it again.

Turn off fast forward, and note the emulator's version and settings with your results.

## What the results can't show

Some games can read the device's own clock, such as those for the N64 and the PSP. Their results also show when the emulator runs the whole
console too slowly. Other games only see the console's clock, which is slow as well in that case, so time those runs with a watch:
each game's page says which kind it is and how long a run takes at full speed.

No game can see pictures that the emulator leaves out.

## Share your results

[Open an issue](../../issues) with the device, the firmware, the emulator and its version, and the picture of the results.

## Build

Each folder has the full source and a `build.sh`. Its page lists the tools it needs.

## License

Our code, pictures and sounds: [MIT](LICENSE). Parts by others are named on each game's page, with their licenses in
[licenses/](licenses/).

The names of the consoles belong to their makers. This project isn't connected to them.
