# Prompt 4: a cast of different people, and an anatomy check

Paste A before building the characters, and B before rendering the film. Replace the words in [brackets].

## A. The cast

```
Build a cast of [7] different people for [a decathlon film]. Nobody may be a recoloured copy of anyone else. All faces are invented; do not base any of them on a real person.

First write a cast table, one row per person, with these columns:
role | age | height and build | skin tone | skull and jaw shape | nose | eyes (shape, colour) | mouth | ears | hair (colour, length, texture) | beard | costume | one feature I would recognise from far away

Rules
1. Any two people must differ in at least 5 columns. Skin tone and costume do not count.
2. Change the real 3D shape of the face: skull, jaw, nose, eyes, mouth. Do not only change colours.
3. Vary the bodies too: a thrower is heavy, a 1500 m runner is lean.
4. Each person must be recognisable as a black silhouette of head and hair.
5. Exception: [the younger self] must have the same face as [the hero], only [younger, longer hair, no knee tape].

Then show me one line-up picture: everybody side by side, same light, same camera, same neutral expression, first the faces, then full bodies. Then show the same line-up in grey, with no skin or costume colours.
In the grey picture, name every pair that could be mistaken for each other and fix it. Repeat until there are none. Do not animate anything before I approve the line-up.
```

## B. The anatomy check

```
Before you render the film, check the anatomy of every person in every shot. Do not trust the overall picture: small mistakes hide in wide shots.

STEP 1. Measure the 3D model, in numbers
- Hands: arms hanging, thumbs point forward and palms face the thighs. Fingers bend towards the palm, never towards the back of the hand. Left and right hands are not swapped.
- Order: thumb, index, middle, ring, little finger. Five on each hand.
- Elbows and knees bend one way only, and never past straight.
- Feet: toes point the same way as the knee, big toes on the inside.
- Spine, neck, shoulders, wrists and ankles stay within normal human range.
- Proportions: arm span is about equal to height, the hips are about half way up, the head is about 1/7.5 of the height.
- Left and right limbs have the same length, and no limb changes length between frames.

STEP 2. Measure the movement, in every frame
- A planted foot does not slide or sink into the ground.
- No limb passes through the body, another person or an object.
- No joint jumps or flips between two frames.
- Running: opposite arm and leg go forward together.
- The body's centre of mass follows a parabola in every jump.

STEP 3. Look at close-ups
For each shot take the start, middle, end and the moment of greatest effort. Crop and enlarge both hands, both feet, the face, and every place where a hand touches something: [shot, discus, pole, javelin, knee, another person].
For each crop answer: which hand is this? where is the thumb? which way does the palm face? does the grip hold the object, or does it float or cut through?

STEP 4. Report
Give me a table: shot | time | person | body part | what is wrong | cause | fix. Include the crops as proof. Write "not checked" for anything you did not check.
Fix the cause in the model, not the single picture. If one hand is wrong, assume every hand made by the same code is wrong. Then repeat steps 1 to 3 on ALL shots.
Do not start the final render until the table is empty and I have seen the close-ups.
```
