# Kaypro II Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download KPBENCH.COM](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/kaypro/KPBENCH.COM)** (14 KB, a program for a Kaypro II, 2, 4 or IV of 1983)

**The emulator needs the computer's own system file (81-149.u47, 81-146.u43 and one for the keyboard), which is copyrighted and not in this download.** We ran the game only with a small start file of our own
(`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, three clouds |
| RACE | a bending road drawn line by line, hills, four cars and your own |
| CROWD | 12 figures that run, jump and push on two floors |
| BATTLE | a maze, a ray for each of 32 columns, five robots |

The game has no sound. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

- **It is a program for the system CP/M, and MAME loads it only while CP/M is running.** Our start file only makes it look that way, so it is untested with a real CP/M. From a disk it is untested too: copy it to a CP/M disk and type `KPBENCH`.
- The computer can show nothing but letters. The picture is made of 80 by 46 blocks: a small o below, quotation marks above, an 8 for both. It is the smaller game that we also made for the ZX81.
- The computer has no clock for programs. The game counts empty letters that go out on the serial line, 60 a second. **Take off a printer or modem that is connected there.**
- It ran as a Kaypro II only. The other models are untested.
- It never goes back to CP/M. Switch the computer off or restart it.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 1.5, 1.7, 1.2 and 1.2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `48F2CC9F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run in MAME 0.289 on a computer gave the right number. Start it with:

```sh
mame kayproii -flop1 YOUR-CPM-DISK -quik KPBENCH.COM
```

It ran on one handheld, an Anbernic RG35XX SP with our own system, and reached its result page with the right check number, in MAME. The time couldn't be measured. Nobody has listened to it there.

It has not been run in another emulator, or on a real computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "KPBENCH.COM"` on Ubuntu 24.04 with the packages sdcc 4.2.0 and python3. This gives exactly the file above. Another version of the tools can give a slightly different file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the Kaypro.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
