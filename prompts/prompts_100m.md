# THE LAST CHANCE: 100 metres (event 1 of 10)

Jungle's three prompts, filled in for this scene. HERO = the decathlete.

**Where this differs from Jungle:** his films are one continuous take. This scene has three shots (before, during, after), so the camera lines say "three shots". His example uses two-box people; running needs moving legs, so this uses jointed figures, which his skill allows for physical action.

---

## Prompt 1: the scene message (you type this to Claude, with his skill switched on)

```text
THE LAST CHANCE: 100 METRES (sports drama, 10 seconds, three shots: before, during, after)

- Place: a straight running track in a huge packed athletics stadium. Night sky, floodlights. Dry and still. The crowd is almost still before the race, then jumps and waves.
- People: HERO, a decathlete with short bleached-blond hair, in a dark blue vest and shorts with a yellow side stripe, white tape on the left knee, number 10. Seven RIVALS in red, yellow, green, white, purple, cyan and orange kit.
- Blocks: the track as a flat red strip with white lane lines 1.22 m apart. The stands as grey slopes with rows of small coloured boxes. A low blue wall in front of the stands. HERO and the RIVALS as jointed figures with real running steps. HERO in dark blue with a yellow head. Each RIVAL in one loud colour with a black head.
- Camera: shot 1 is a slow push-in on the face of HERO. Shot 2 is a fast side track at the speed of HERO. Shot 3 is a low push-in in front of HERO.
- Steps:
  1. Second 0 to 3: HERO holds the set position, hands on the start line, head down. HERO breathes. At second 1 HERO starts to lift the head and looks down the track. At second 2 HERO blinks once. The camera pushes in slowly.
  2. Second 3 to 7: cut. HERO sprints at 10 m/s. The camera runs beside HERO. The RIVALS start level and drop slowly behind.
  3. Second 7 to 10: cut. HERO crosses the finish line. At second 8 both arms go up and HERO shouts. HERO slows to a jog. Confetti falls. The camera stays low and moves closer to HERO.
Notes: use jointed figures for the running. The feet must touch the track. The crowd and confetti go in the film prompt.
```

**Makes:** the Blender sequence.

## Prompt 2: ask for the film (Jungle's own words, only the model is a choice)

```text
Now make the film with [VIDEO MODEL] at [RESOLUTION].
```

For our no-cost route, this becomes:

```text
Now render the film with our C++ renderer at 960 x 402.
```

## Prompt 3: the film prompt (only for an AI video model; the C++ route does not use it)

Attach: @Image1 = HERO in athletics kit, @Image2 = the stadium, @Video1 = the Blender video. Neither picture has been made yet.

```text
Generate a new cinematic film whose camera, framing, cuts and motion follow @Video1 exactly.
@Video1 is a coarse blockout. It gives only camera movement, timing and where each subject is.
Ignore its flat colours, grey surfaces and simple body shapes: nothing in the final shot is a box or a doll.

CAST MAP
- Dark blue figure with the yellow head = HERO, exactly as in @Image1: a decathlete in a dark blue vest and shorts with a yellow side stripe, white tape on the left knee.
- Red, yellow, green, white, purple, cyan and orange figures with black heads = seven different RIVALS, all elite decathletes, each in a plain kit of the same colour as the figure.
- Flat red strip with white lines = a red synthetic running track with white lane lines, exactly as in @Image2.
- Grey slopes with small coloured boxes = steep stadium stands filled with thousands of real spectators, exactly as in @Image2.
- Low blue wall = a glowing blue LED board with abstract moving stripes, not lettering, not logos.
- White rectangles under the roof = stadium floodlights.
- Dark sky = clear night sky, no wind, no rain.

SCALE: HERO 1.86 m; each lane 1.22 m wide; LED board 1.1 m high; stadium roof 24 m above the track.

CAMERA: three shots with two hard cuts, at 3.0 s and 7.0 s: slow push-in on the face, fast side track beside HERO, low push-in in front of HERO, following @Video1.

TIMELINE
0.0-3.0 s: HERO holds the set position with both hands on the start line, head down. HERO breathes slowly. At 1.0 s HERO starts to lift the head and looks down the track. At 2.0 s HERO blinks once. The face shows fear held under control. The camera pushes in slowly.
3.0-7.0 s: HERO sprints at 10 m/s. The camera races beside HERO. The RIVALS start level and drop slowly behind. The face of HERO shows full effort, cheeks shaking.
7.0-8.0 s: HERO crosses the finish line ahead of the RIVALS.
8.0-10.0 s: HERO raises both arms and shouts with joy and relief, slowing to a jog. Confetti falls. The camera stays low and moves closer to HERO.

LOOK: photorealistic, shot on ARRI Alexa, wide lens, night floodlights with a cool rim light, sweat on the skin, light haze in the air, muted sports-drama grade, fine film grain, natural motion blur.
AUDIO: 0.0-3.0 s near silence, slow breathing and one heartbeat; a starting gun at 3.0 s; fast spikes on the track and a rising crowd roar; the roar peaks at 8.0 s with the shout of HERO. No music. No speech.
KEEP: natural arms and hands, a real face, feet touching the track, no visible blocks, no extra cuts, no camera moves beyond @Video1, no lettering and no logos, tape stays on the left knee of HERO.
```
