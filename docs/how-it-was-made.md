# How it was made

## The idea

A quiet, cozy cooking scene that feels like a moment from an anime film: slow at the start, a satisfying rhythm in the middle, and everyone around the table at the end. The food is the heart of it. All the characters and settings are original.

The rules were simple: no AI image or video generation, and nothing that looks like 3D, vector art or a puppet. Every frame should pass as a drawing.

## The nine shots

| | Shot | Frames |
|---|---|---|
| 1 | A farmhouse in falling snow | 132 |
| 2 | Grandmother at the kitchen counter | 108 |
| 3 | Chopping green onions | 90 |
| 4 | Cracking an egg into the pot | 120 |
| 5 | The cat wakes by the stove | 96 |
| 6 | The lid comes off | 156 |
| 7 | Lifting the noodles | 96 |
| 8 | The child's first sip | 120 |
| 9 | Together at the table | 158 |

That's 1,076 frames at 24 fps, in 1920 × 1080.

## Backgrounds

Each background starts as a Blender scene built by `room.py` or `ext.py`. Blender saves three pictures of it: the lit scene, a map of which pixel belongs to which object, and the direction every surface faces.

`paintbg.py` then repaints the whole picture. It lays down thousands of brush strokes, picks up color from the lit scene, follows the grain of each object (along a plank, across a brick), and stops at each object's edge. The original render is never shown.

The farmhouse gets an extra pass of hand-placed paint for its glowing paper windows, icicles, firewood and drying persimmons. The mountains and cedar trees never go through Blender at all. They're painted stroke by stroke.

## Hands and characters

Hands are the hardest thing to draw, so the film uses a 3D hand the way an animator uses a photo reference:

1. Pose the hand, and work out what's in front of what.
2. Trace the outline, the gaps between fingers and the edge of the shadow.
3. Smooth those traces and ink them again with a pen that swells and tapers.
4. Fill with flat skin color and one hard-edged shadow, then add fingernails and creases.

The cat, the grandmother and the seated child are sculpted from soft blobs, then traced the same way. The child's close-up is drawn directly in 2D.

In the chopping shot, the hands, knife and onions are all traced together, so nothing can overlap the wrong way. The knife's steel, with its wavy temper line and glint, is drawn on top in 2D.

## Keeping it steady

When every drawing is made from scratch, small things can flicker. Two habits kept it calm:

- **Draw once, hold it.** Drawings are saved and reused, and most stay on screen for two frames.
- **Carry the shadow along.** If each pose worked out its own shadow, patches would blink on and off. Instead, the grandmother's shadow is drawn once and moved with her, and the cat's stays put while it breathes.

## Food

The udon is drawn entirely in 2D. Noodles are bundles of separate strands that cross and tangle. The broth is layered in two steps of clear amber, with a broken line of light where it meets the noodles. The egg yolk, tempura and carrots get small, bright, hard-edged highlights, because that's what makes anime food look delicious.

## Steam and fire

Steam is a real fluid simulation. Its smooth density is cut into a few flat steps, which turns soft fog into curling, drawn-looking shapes.

Fire is scrolling noise stretched upward into tongues, then sorted into six flat colors from dark red to pale yellow.

## Sound

The score is written in code and played with recorded notes from a real piano, strings, woodwinds, harp and glockenspiel. The sound effects are real recordings, such as a knife on a board, a ceramic lid and a cat's trill. Each one is placed on the exact frame where it happens on screen.

## Finishing

Every frame gets lamplight and firelight, a soft glow on bright areas, slightly darker corners and a little film grain. The shots are then joined and encoded with ffmpeg.

## Tools

Python, Blender, Skia, NumPy, SciPy, OpenCV, Numba, scikit-image and ffmpeg, all running on two CPU cores.
