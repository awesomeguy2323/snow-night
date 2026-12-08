# Snow Night

A 45-second hand-drawn-style anime short. Snow falls on an old farmhouse, and inside, a grandmother cooks a pot of udon.

[![Snow Night](docs/images/2_kitchen.jpg)](Snow%20Night.mp4?raw=true)

**[⬇ Download the film](Snow%20Night.mp4?raw=true)** (45 seconds, 1080p, sound on, 60 MB)

| | | |
|---|---|---|
| ![Farmhouse in the snow](docs/images/1_farmhouse.jpg) | ![Chopping green onions](docs/images/3_chopping.jpg) | ![Cracking an egg](docs/images/4_egg.jpg) |
| ![The cat by the stove](docs/images/5_cat.jpg) | ![The finished udon](docs/images/6_udon.jpg) | ![Lifting the noodles](docs/images/7_noodles.jpg) |
| ![The child with a warm bowl](docs/images/8_child.jpg) | ![Together at the table](docs/images/9_together.jpg) | |

## How it was made

Claude, Anthropic's AI model, made the film by writing code. **No AI image or video generator was used.** Every brush stroke, ink line and splash of steam comes from the Python in this repository.

It runs at 24 fps with most drawings held for two frames, the way traditional anime is shot. Everything was rendered on the CPU, with no GPU.

![From 3D layout to finished frame](docs/images/process.jpg)

*Top left: the 3D layout. Top right: the same view split into objects. Bottom left: the layout repainted in brush strokes. Bottom right: the finished frame.*

1. **Lay out the room.** Blender builds the kitchen and farmhouse from code. These renders only set the perspective and lighting, like a background artist's rough layout.
2. **Paint it.** A brush engine covers each layout with gouache-style strokes that follow every object's surface.
3. **Draw the characters and food.** Each drawing gets ink lines that swell and taper, flat color, and hard-edged shadows.
4. **Add steam, fire and snow.** The steam is a real fluid simulation, cut into flat shapes so it looks drawn.
5. **Finish.** Lamp glow, color, a touch of grain, then the music and sound.

There's more in **[How it was made](docs/how-it-was-made.md)**.

The film was made from this **[prompt](PROMPT.md)**. A follow-up prompt was used to improve minor errors in the initial output.

## What's in here

| Files in `src/` | What they do |
|---|---|
| `s1.py` to `s9.py` | The nine shots, in order |
| `room.py`, `ext.py` | The kitchen and the farmhouse, built in Blender |
| `paintbg.py`, `bgfin.py` | Turn the Blender layouts into painted backgrounds |
| `s1_paint.py`, `s1_plates.py`, `s1_over.py`, `trees.py`, `outside.py` | Paint the snowy landscape |
| `core.py`, `brush.py` | Ink lines, flat color, brush strokes and the final look |
| `toon3d.py`, `s3geo.py`, `s6hand.py` | Hands, the knife and the green onions |
| `blob.py`, `child.py` | The cat, the grandmother and the child |
| `food.py`, `dish.py`, `lid.py` | The udon and its pot |
| `fluid.py`, `fx.py` | Steam, fire and snow |
| `music.py`, `sfx.py` | The score, the sound effects and the mix |
| `shot.py`, `stills.py` | Render a shot, or pull frames out of the film |

## Build it yourself

You need Python 3.13, ffmpeg, and the [recordings](samples/README.md) for the sound. Run everything from the top folder:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash scripts/build.sh
```

The film comes out as `out/Snow Night.mp4`. Expect it to take an hour or so on two CPU cores.

To try a single frame once the backgrounds are built:

```bash
python3 src/s5.py still 80    # saves preview/s5_0080.png
```

The steps were tested one at a time, but not as a single start-to-finish run, so a rebuilt film may differ slightly from the one here.

## Credits

- **Made by:** Claude, by Anthropic
- **Piano:** [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano) by Alexander Holm, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The notes were re-pitched, trimmed and mixed.
- **Strings, woodwinds, harp and glockenspiel:** [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), CC0
- **Sound effects:** [twenty Freesound recordings](samples/README.md), all CC0
- **Hand model:** [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles), [MIT license](src/hand-LICENSE.md)
