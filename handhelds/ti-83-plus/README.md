# TI-83 Plus Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ti83p.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/ti-83-plus/ti83p.zip)** (11 KB, for the TI-83 Plus calculator in MAME)

**Don't unpack the download and don't rename it.** The zip is the game, and it takes the place of the calculator's own programs. Put it into MAME's rom folder and start the system `ti83p` without any other file.

**If you have a real `ti83p.zip` there, keep it somewhere else first.** MAME warns about a wrong check sum and starts the game all the same.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 16 trees, 6 saucers and clouds over land in perspective, our ship and its shots |
| RACE | a road that bends, 16 trees beside it and 8 other cars in several sizes |
| CROWD | 18 figures that run, jump and push each other over a moving floor |
| BATTLE | a maze, one ray for each of 24 columns, 4 robots that are as tall as they are near |
| Sound | none: the calculator has no loudspeaker |

The picture is black and white, on 96 by 64 points. The processor draws everything itself.

**The few pictures a second are what the calculator can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures a second in the calculator's own time, **not the speed of the emulator**. Full speed shows 10, 10, 10 and 8. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `0D12924F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and 0.289 on a computer gave the right number. Start it with:

```sh
mame ti83p
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.3 seconds from the first scene to the result page, full speed is 42, with at most 32 % of one processor core, in MAME.

It has not been run on a real calculator. MAME is too heavy for slower handhelds. **Don't put this file on a real one: it would replace the calculator's own programs.**

<details>
<summary><b>Build</b></summary>

`bash source/build.sh ti83p.zip` on Ubuntu 24.04 with sdcc 4.2.0 and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No program of the maker is in it, and the game isn't made or approved by Texas Instruments.

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
