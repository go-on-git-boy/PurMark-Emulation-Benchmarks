# Clean pixel art straight from the Dreamcast version

`PLAIN=1 W=160 H=224 OVER=6 ./hostp SCENE STEP [LAST EVERY]` writes raw pictures (red, green, blue, cover; one byte each) of the Dreamcast game's own scenes: same places, figures, camera and timing, but drawn as pixel art. Every material has one colour, light has three steps, the sky has bands, smoke is left out, and a dark line of one point goes around everything that stands in front of something else. No point is a mixture, so there are no dots and no noise.

- SCENE: 0 FLIGHT, 1 RACE, 2 CROWD, 3 BATTLE, 4 title, 5 results. STEP: 0 to 599.
- W, H: size in points, with the 640x480 screen stretched over them. VX VY VW VH: only a part of that screen.
- INK=99: no dark line. PLAIN=0: the pictures as they really are.
- LAYERS=bits: 1<<n draws only what stands behind MARK(n) in build/scenes.h, bit 16 is everything see-through.
- CT (camera stands still at this second), CAR, LEVEL, HEAD, NECKP, KIT, STR, BAND, MICOFF, GATE ... : single figures, see patch.py. SAY=1 writes where every figure stands.
- master.py: shot(scene, step, w, h, layers, last, every, **settings) gives numpy arrays; set PLAIN=1 in the environment.
- b.sh builds everything again; plain.py is what adds the clean drawing.

Pictures from this tool are no pictures of a console. Show only what a console's own game shows in its emulator.
