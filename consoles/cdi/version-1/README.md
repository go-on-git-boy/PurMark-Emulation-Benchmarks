# CD-i Engine Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download CD-i Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/cdi/version-1/CD-i%20Engine%20Benchmark.zip)** (402 KB, for the Philips CD-i)

Unpack it into a folder of its own and open `CD-i Engine Benchmark.chd`. `cdimono1.zip` has to stay beside it, without unpacking it.

**About `cdimono1.zip`:** the emulator looks for the console's own start program under this name. Ours holds only our own program, without any part of the maker's. The emulator's log says that its sums are wrong. That is right.

- **If your system (BIOS) folder has a real `cdimono1.zip`, the emulator takes that one, and this game doesn't start.** Move the real one away for the test, and put it back afterwards.
- **Never replace a real one with ours.** Other CD-i games would stop working.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **51 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 45.7 seconds in the core CD-i 2015.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4570 / your measured seconds.**
- **CHECK NUMBER:** made from all steps. **Version 1 has to show `9A7DF210`.** Another number means that the emulator calculated something differently.
- **PICTURES:** 946 of 946.
- **TURNS THE CONSOLE CAME TOO LATE:** how often the emulated console itself needed longer than planned, **not the speed of the emulator**. It should be 8 in the core CD-i 2015.
- **THE CONSOLE'S OWN CLOCK:** 45.7 seconds in the core CD-i 2015. It runs slower together with the emulator, so it can't replace your watch.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 cores of Philips CD-i 2015 and SAME CDi on a computer gave the right number.

**Compare only results of the same emulator.** SAME CDi also counts the slow memory of the real console, so there the run takes about 100 seconds at full speed. The speed in per cent is then 100 times the console's own clock on the result page, divided by your measured seconds.

It has not been run on a real console.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 46.7 seconds instead of 45.7, with at most 61 % of one processor core, and the right check number.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by Philips.

No library is linked in.
