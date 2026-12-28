# DS Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download DS Benchmark.nds](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/nds/DS%20Benchmark.nds)** (2.0 MB, for a Nintendo DS)

Both screens show the same picture.

No BIOS or firmware file is needed in melonDS DS, DeSmuME and NooDS. The older core called `melonds` stays white without such files, so use melonDS DS.

It plays by itself, needs no button, and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60.0. |
| FULL SPEED, YOUR SPEED | The four scenes in the console's own time, as it should be and as it was. The console has no clock that shows the real time: use a watch. |
| SAME RUN CHECK | A number made from everything that moves by the game's rules. **Version 3 has to show `1F81E066`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

- Full runs on a computer gave the right number and 60 pictures a second in melonDS DS, DeSmuME and NooDS (x86), and in melonDS DS for arm64.
- **On an Anbernic RG35XX SP with our own system, in the emulator DraStic:** 60 pictures a second in every scene, 42.0 seconds, the right number, busiest processor core 69 % on average (charger plugged in). DraStic isn't free, so it isn't in our core pack.
- In melonDS DS and DeSmuME it is, by calculation, far too heavy for that handheld.
- It has not been run on a real DS. The place for the maker's logo in the file is empty, so a real console's start program would refuse it. Flash cards usually don't look.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models and letters were made for this game. The music is "RIFFAGE" by go-on-git-boy, under the same license. The voice in CROWD is from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA and the trucks are drawn from [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, both public domain (CC0). It isn't made or approved by Nintendo.

Parts by others that are linked into it:

- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
