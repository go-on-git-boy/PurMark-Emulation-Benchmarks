# Xerox Alto Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Xerox Alto Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/alto/Xerox%20Alto%20Benchmark.zip)** (14 KB, for the computer Xerox Alto II of the 1970s with 64K words of memory, in MAME)

Unpack the zip into an empty folder, but leave `alto2_cpu.zip` inside it packed. Start MAME in that folder:

```sh
mame alto2 -rompath . -skip_gameinfo -autoboot_script "start in MAME.lua" -autoboot_delay 0
```

If MAME waits with a warning, press a key.

**The file name `alto2_cpu.zip` belongs to another thing.** The Alto can't do anything without a control program inside its processor, and that one belongs to Xerox. So we wrote our own, and MAME finds it only under this name. MAME warns about wrong check sums for that reason. Nothing of Xerox's is inside, and no system file is needed. **If you have a real file with this name, keep it, and don't put ours in its place.** Ours knows only what this game needs, and can't start other Alto programs.

**For emulators only.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second, and the fewest in one second, by the emulated computer's clock: 4.8, 3.2, 4.5 and 3.4. They stay the same when the emulator is too slow, only your watch shows that. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `24B01477`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the emulated computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number.

It has not been run on a handheld or on a real Alto.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tones were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Xerox.

No library is linked in.
