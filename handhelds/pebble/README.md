# Pebble Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download pebble-benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/pebble/pebble-benchmark.bin)** (43 KB, for the first Pebble watch, in Pebble's own emulator)

**For emulators only. Don't write it onto a real watch.** It has the form of a firmware file, so it would take the place of the watch's own software.

Start it in [Pebble's QEMU](https://github.com/pebble/qemu), with an empty file `flash.bin` of 4 MB beside it:

```sh
qemu-system-arm -machine pebble-bb2 -cpu cortex-m3 -kernel pebble-benchmark.bin -pflash pebble-benchmark.bin -mtdblock flash.bin
```

No system file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `E9AAFAED`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

A slow device takes longer for a run.

## Where it runs

Three full runs on a computer gave the right number in Pebble's QEMU, built from its source, at full speed. The emulator shows white as gray, because the light of the watch is off.

It has not been run on a handheld or on a real watch.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Pebble.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
