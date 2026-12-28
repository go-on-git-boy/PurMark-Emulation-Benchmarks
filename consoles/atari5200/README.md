# Atari 5200 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 5200 Benchmark.a52](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/atari5200/Atari%205200%20Benchmark.a52)** (32 KB)

It plays by itself, needs no button, and stays on its result page. No system file is needed.

**Take the time with a watch, from the first picture of FLIGHT to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** pictures a second in the console's own time, **not the speed of the emulator**.
- **Check number:** made from everything that moves. **Version 3 has to show `662C769A`**, and "as it should be".

## Where it runs

- Full runs on a computer gave the right number in a5200 (x86 and arm64) and in Atari800 (x86, 5200 mode, which has a much darker palette).
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode, with the right check number. The player reported no slowdown.
- It has not been run on real hardware.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, sounds and program were made for this game, and the notes follow "RIFFAGE" by go-on-git-boy. No start program or logo of the console's maker is in it, and the game isn't made or approved by Atari.

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
