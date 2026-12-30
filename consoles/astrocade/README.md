# Bally Astrocade Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Bally Astrocade Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/astrocade/Bally%20Astrocade%20Benchmark.zip)** (285 KB, a 512 KB cartridge for the Bally Astrocade, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `astrocde.zip`, four bytes that jump into the cartridge. It is the same as in version 1.

**Put it into MAME's rom folder only if you have no `astrocde.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file. Start the game with:

```sh
mame astrocde -cart "Bally Astrocade Benchmark.bin"
```

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 20. |
| SAME RUN CHECK | A number made from the picture memory. **Version 2 has to show `BBE1DDF4`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are stored as pictures. 20 times a second the console loads what changes from the cartridge. It also gives the screen new colors every few lines on the way down.

## Where it runs

- A full run on a computer gave the right number at full speed in MAME 0.264. A few thin lines show where the colors change.
- On an Anbernic RG35XX SP (2026-12-29), MAME: right check number, full speed (59.5 pictures a second, 3 late), busiest processor core 58 %.
- Not run on a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Bally.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
