# Code of the second film

Nine Python files make the film in [`docs/decathlon/decathlon.mp4`](../../docs/decathlon/decathlon.mp4). How they came to be, and how the arm faults were repaired: [the development journey](https://az9713.github.io/opus-5.6-decathlon-animation/docs/decathlon/development-journey.html).

| File | What it does |
|---|---|
| `athletes.py` | Builds five athletes from MakeHuman, with kit. Writes `assets/athletes.blend`, `skeleton.json`, `skin.npz` |
| `motion.py` | Skeleton, collarbones, fitting of recordings to a body, solver for gravity and planted feet |
| `skin.py` | The skin without Blender, and `untangle`: moves an arm out of the body by a small turn |
| `events.py` | The 29 movements. Writes `assets/clips/*.npz` |
| `check.py` | Physics and anatomy test: gravity, foot slide, joints, spin, sudden jumps |
| `overlap.py` | Skin-through-skin test in Blender, 120 instants per second, with a planted fault as control |
| `scene.py`, `shots.py` | Stadium, crowd, equipment; cameras and timing |
| `film.py` | Captions, computed sound, the finished file |

## Run it

You need Python 3.13 with `numpy scipy pillow`, Blender 5.3 with the MPFB add-on, and ffmpeg. The film was made on Windows; `film.py` uses the Windows font Bahnschrift.

Not included, because they belong to other projects:

- **Recordings.** Download [AthleticsPose](https://github.com/SZucchini/AthleticsPose) (CC BY-NC-SA 4.0). Copy the folders of `data/AthleticsPoseDataset/raw_markers_in_world/` from its `data.zip` into `assets/mocap/`. `events.py` names the 28 files that it reads.
- **MakeHuman parts** (hair, eyes, shoes, skins). Put them in `assets/mh/`. `athletes.py` names them.

```bash
blender -b -P athletes.py
python events.py
python check.py
blender -b -P overlap.py
```

`events.py` and `overlap.py` accept names, for example `python events.py discus`. All 29 movements must pass both tests. Then render each shot and join them:

```bash
blender -b -P scene.py -- discus frames all 1920
python film.py frames film.mp4
```

The shot names are in `ORDER` at the end of `shots.py`. There are 1,929 pictures. Run one render at a time on a card with 4 GB: two at once were slower.

## Licence

The body data in `assets/` comes from MakeHuman (CC0). Movements that `events.py` makes from AthleticsPose fall under CC BY-NC-SA 4.0. No separate licence has been chosen for the code yet.
