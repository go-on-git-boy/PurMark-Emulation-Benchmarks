# X16 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download X16 Benchmark.prg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/x16/X16%20Benchmark.prg)** (37.8 KB, for the Commander X16)

It is an ordinary BASIC program file: LOAD and RUN it, or give it to an emulator that starts programs by itself. The emulator needs the computer's own ROM (`rom.bin`), which is not included here.

**It has not been run on a real Commander X16 yet.** See [Where it runs](#where-it-runs).

It needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result screen.** The game only knows the emulated computer's time, not the real one. At full speed it is 42 seconds.

![The title page, the four scenes and the result screen](pictures.png)

## The result screen

| Name | Meaning |
|---|---|
| SCORE = 42000 / SECONDS | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second. They show whether the emulated computer keeps up, **not the speed of the emulator**. Version 1 shows 20.0, 30.0, 30.0 and 14.7. |
| SAME RUN CHECK | A number made from the positions of everything that moves. **Version 1 has to show `6B1C1CB6`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run so far only on computers, in x16emu: RetroArch's official x86 core of 2026-12-24 with its default settings, and builds of commit 9b49298 (based on emulator release r50). All full runs gave the right SAME RUN CHECK.
- It ran with the computer's official ROM (release r49) and with a small start ROM made for the tests, with the same SAME RUN CHECK. The game uses no routine of the official ROM. It only relies on that ROM starting the program and passing interrupts on through address `$0314`.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of the emulator, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack): 97 to 100 % speed with an older build, 98 % for the whole run with the newest one, and the right check number.
- It needs a VERA with the FX functions (firmware 0.3.1 or later), and an emulator that has them.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, tables, tune and letters were all made for this game.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
