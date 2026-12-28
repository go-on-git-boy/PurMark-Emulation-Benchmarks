# HP 9845C Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download HP 9845C Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/hp9845/HP%209845C%20Benchmark.zip)** (6 KB, for the HP 9845C, a desktop computer of the HP 9800 family with colour graphics)

**No system file is needed.** Unpack the zip and keep its folder `hp9845c` as it is. FOLDER below is the folder that `hp9845c` lies in.

**The file names belong to another thing.** MAME starts this computer only with files of these names, so the game takes the place of the computer's own system. The other four files are empty. Nothing of Hewlett-Packard's is inside, and MAME warns about wrong check sums. **If you have the real files, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| Numbers beside the scenes | Pictures a second in the computer's own time, **not the speed of the emulator**. Full speed shows 5.3, 6.6, 3.9 and 5.4. |
| OK, with a number | A number made from everything that moves. **Version 1 has to show `B6624CC2`** and "OK". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.289 on two computers gave the right number. Start it with:

```sh
mame hp9845c -rompath FOLDER
```

It runs in MAME. We haven't tried it on a handheld yet.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Hewlett-Packard.

No library is linked in.
