# Emulator benchmark ROMs

Self-made games that measure how fast an emulator runs. Each one plays by itself, the same way on every run, counts its own
frames and shows the results on its own screen. So you can compare emulators, settings, firmwares and devices without any other
tool. They work with any emulator for the system that can load them.

All of them are free to use, share and change. **They contain no parts of commercial games and no BIOS files.**

**No game is ready to download yet.** The first ones, for the Dreamcast and the Nintendo 64, are being finished.

## How to run a benchmark

1. Download the game, copy it to the folder of its system, and start it. Don't press anything.
2. Wait until the results appear, and take a photo or a screenshot of them.
3. For a comparison, change only one thing at a time and run it again.

Turn off fast forward, and note the emulator's version and settings with your results.

## What the results can't show

A game only sees the emulated console. If an emulator runs the whole console too slowly, the console's clock is slow as well,
and the game may not notice. It also can't see pictures that the emulator leaves out. So time the run with a watch too: each
game's page says how long it takes at full speed. If it takes longer, the emulator is too slow by that much.

## Share your results

[Open an issue](../../issues) with the device, the firmware, the emulator and its version, and the picture of the results.

## Build

Each folder has the full source and a `build.sh`. Its page lists the tools it needs.

## License

Our code, pictures and sounds: [MIT](LICENSE). Parts by others are named on each game's page, with their licenses in
[licenses/](licenses/).

The names of the consoles belong to their makers. This project isn't connected to them.
