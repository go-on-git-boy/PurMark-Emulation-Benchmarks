# Build

`bash source/build.sh "Channel F Benchmark.chf"` on Ubuntu 24.04 with python3, Pillow and numpy. This gives exactly the file above.

## Notes

- The game rules and the check number are version 1's (`logic.py`).
- The computer draws every picture (`render.py`, placed and moved as in the Dreamcast version) and the console writes only the points that change. The 64 KB of the console's addresses hold about 800 such changes.
- The console has 102 by 58 points that show, four colours in a line, and three tones without a volume setting. So a thing moves only when it has moved by more than a point, the tune is three tones, and its loudness at FreeChaF's output is about -20 LUFS.
- A step draws and then waits (`pad.txt`), so that each scene takes 10.5 seconds in FreeChaF.
