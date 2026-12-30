# THE LAST CHANCE

A two and a half minute decathlon film made with code. An athlete who lost the gold by one step, four years ago, gets one more chance. In the last race he has to pass his younger self.

Blender, Python and measured human motion. No AI video model, no paid service, rendered on a small cloud computer without a graphics card.

## Watch it

[![Play the film](docs/poster_play.jpg)](https://az9713.github.io/opus-5.6-decathlon-animation/docs/#play)

**Click the picture.** The film opens on its [page](https://az9713.github.io/opus-5.6-decathlon-animation/docs/) and plays there, with buttons to jump to each event. If your browser blocks automatic playback, press the play button once. Sound on.

The file itself: [`docs/film.mp4`](docs/film.mp4) (1280 x 536, 24 pictures per second, 2 min 32 s, 24.5 MB).

## The second film

[![Play the second film](docs/decathlon/poster.jpg)](https://az9713.github.io/opus-5.6-decathlon-animation/docs/decathlon/development-journey.html)

Opus 5.6 made a second decathlon film from one short request, with no anatomy corrections from the user before delivery. **[Watch it and read why the two are so different](https://az9713.github.io/opus-5.6-decathlon-animation/docs/decathlon/development-journey.html)**, including the arm faults that nobody had pointed at, their five causes and the repair. The file: [`docs/decathlon/decathlon.mp4`](docs/decathlon/decathlon.mp4) (1280 x 536, 1 min 19 s, 17 MB). Its code: [`code/decathlon/`](code/decathlon/).

## Read how it was made

- **[The development journey](https://az9713.github.io/opus-5.6-decathlon-animation/docs/journey.html)** ([Markdown](DEVELOPMENT-JOURNEY.md)): every decision with the options that lost, every failure with its fix, and why the anatomy would not converge until it was measured.
- **The method it started from**, CyberJungle's previz workflow:
  - [Box video to film, step by step](https://az9713.github.io/opus-5.6-decathlon-animation/docs/windmill/)
  - [Three prompts behind the windmill film](https://az9713.github.io/opus-5.6-decathlon-animation/docs/three-prompts.html)
  - [Prompts matched to the video](https://az9713.github.io/opus-5.6-decathlon-animation/docs/prompts-matched.html)

![The 100 metres, from the first C++ renderer to the finished film](docs/img/look_100m.jpg)

## What is in this repository

| Path | What it is |
|---|---|
| `docs/` | The website: player, journey, method pages, film, pictures |
| `prompts/` | The scene message for all twelve scenes, the 100 m prompt set, the film prompts for a video model (not used), and the prompts for a varied cast and an anatomy check |
| `code/film.py` | All twelve scenes, cameras and timing |
| `code/rig.py`, `act.py`, `mocap.py`, `fit.py`, `pushfit.py` | Skeleton, movement, recorded motion, elbow fitting, and keeping skin out of skin |
| `code/human.py`, `athlete_bl.py`, `stage.py` | The athlete, his kit and face; the stadium and crowd |
| `code/audit.py`, `check_motion.py` | Measure joints, contacts, gravity and jerks in every picture |
| `code/sound_film.py`, `titles.py`, `finish.sh` | Soundtrack, titles, the finished file |
| `code/mocap.npz`, `arms.json`, `elbows/`, `push/` | Measured and solved motion data |
| `code/cpp/`, `code/colab/` | The first 100 m test: a renderer written in C++ and CUDA. The CUDA version compiles but has never run on a graphics card |
| `code/decathlon/` | All code of the second film, with its own [README](code/decathlon/README.md) |
| `code/checks/` | About 180 small measuring and editing scripts, as they were used. A lab notebook, not a tool |
| `code/old_body/` | The version with the simpler body, kept for comparison |

## Render it yourself

You need Python 3.13, ffmpeg, about 8 GB of free memory for the crowded scenes, and patience: the whole film took 9 hours on 4 processor cores.

```bash
pip install bpy==5.3.1 numpy
```

```bash
git clone --depth 1 https://github.com/makehumancommunity/makehuman && export MH_DATA="$PWD/makehuman/makehuman/data"
```

One picture, to test the set-up (javelin, picture 100, about a minute and a half):

```bash
cd code && python3 film.py s09 test 960 402 9 100-100
```

The whole film. It can be stopped and started again:

```bash
bash render_two.sh && bash finish.sh the_last_chance.mp4
```

`render_two.sh` runs two scenes at a time and needs about 16 GB. With less, use `render_all.sh`. Set `PY` if your Python has another name, and `WORK` to choose the folder for temporary files.

## Known limits

- Skin and hair still look like a game character's. The picture is rendered at 960 x 402 and enlarged.
- The soundtrack's timing and loudness were measured. It was not mixed by ear.
- The recorded athletes behind the motion checks are university level, and the long jump, high jump and vault had no 3D recordings to compare with.

## Credits and licence

- **Motion reference:** AthleticsPose, T. Suzuki, R. Tanaka, C. Yeung, K. Fujii, 2025, [github.com/SZucchini/AthleticsPose](https://github.com/SZucchini/AthleticsPose), [arXiv 2507.12905](https://arxiv.org/abs/2507.12905), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Changes: joint directions fitted to the film's athlete, retimed and smoothed.
- **Human model:** [MakeHuman](https://github.com/makehumancommunity/makehuman) (CC0). Its data is not included here.
- **Workflow and quoted prompts:** CyberJungle, from [his video](https://www.youtube.com/watch?v=I1s7ronhLZQ) and the files he shares with it. The words quoted from him remain his.

The films and the motion data (`docs/film.mp4`, `docs/decathlon/decathlon.mp4`, `code/mocap.npz`, `code/arms.json`) are adapted from AthleticsPose, so they are shared under **CC BY-NC-SA 4.0**: non-commercial use, keep the credit, same licence. No separate licence has been chosen for the code yet.

All faces are invented. This film is not connected with the Olympic Games.
