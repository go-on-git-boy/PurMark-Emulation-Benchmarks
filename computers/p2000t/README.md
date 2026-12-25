# P2000T Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Philips P2000T Benchmark.cas](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/p2000t/Philips%20P2000T%20Benchmark.cas)** (24 KB, for a Philips P2000T with 32 KB)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

No system file is needed, the emulator brings its own.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's
own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run draws about twice as much as in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The load on the emulator stays about the same: the emulated processor was already busy all the time, so the new things are paid for with faster
drawing.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 3.3 | hills made of lines (8 by 11 corners), six ships, clouds, explosions, sun |
| RACE | 3.5 | a bending road drawn line by line, 6 cars and 6 trees in many sizes, hills |
| CROWD | 3.3 | 48 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 2.5 | a maze, one ray for each strip of the picture, 16 robots, up to 10 shots |

Sound: clicks from the beeper. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The tape starts by itself.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 3, 3, 3, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `7A478053`** and "as it should be". Another number means that the emulator calculated something differently. **The official M2000 0.9.3 shows `88A5B68E` and "NOT AS IT SHOULD BE". That is a fault of the emulator, not of your device or the game**, and the speed isn't affected. See [The fix for M2000](#the-fix-for-m2000). |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Full runs in RetroArch on a computer: the official x86 core of M2000 0.9.3 showed `88A5B68E`, see CHECK above. The same emulator with our fix showed `7A478053`.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 41.7 seconds from the first scene to the result page, full speed is 42, with at most 12 % of one processor core, in the core M2000, repaired by us.

It has not been run on a real computer yet. Nobody has listened to its sound yet.

## The fix for M2000

[m2000-overflow-flag.patch](m2000-overflow-flag.patch) changes four lines of the emulator. When its processor subtracts or compares, M2000 0.9.3 works out the
overflow flag from the wrong number, so comparisons of numbers with a sign can go wrong. With the fix it uses the right one. Nothing else changes.
The file is source code. A finished emulator isn't in this repository.

```sh
git clone https://github.com/p2000t/M2000 && cd M2000
git checkout dd0e04b12526e79ffd4dec27ba8969f36a627e9d
git apply /path/to/m2000-overflow-flag.patch
make -C src/libretro
```

This makes `src/libretro/m2000_libretro.so` for the computer that builds it. We ran it only on a computer (x86), and only with this game: it showed `7A478053` and
"as it should be", at the same FPS. No other P2000T program was tried.

For handhelds with the Allwinner H700 chip, the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack/blob/main/cores/p2000t-m2000/README.md) has a script that builds M2000 with this fix. That build showed `7A478053` too, on a computer. Another build with the same fix ran on the handheld.

M2000 is by Marcel de Kogel and the M2000 team, under the [GNU GPL version 3](https://github.com/p2000t/M2000/blob/main/LICENSE), and our fix is under the same license, not under the
license of the game. It isn't part of M2000 and isn't approved by its makers.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Philips P2000T Benchmark.cas"` on Ubuntu 24.04 with the packages sdcc 4.2.0, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed. The fix for M2000
has its own license, see above.
The program, pictures, maze and tune were all made for this game. The text pages use the letters built into the computer. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Philips.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
