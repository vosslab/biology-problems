# Fun bonus questions

These generators supply the nonmatching questions on an exam's Fun Points page.
Disney and other matching banks remain in [bonus_content](../matching_sets/bonus_content).

Run from the repository root. Each run draws fresh scenario data with the usual BPQ helpers.

```bash
source source_me.sh && python3 problems/bonus-problems/mental_rotation.py -d 5
source source_me.sh && python3 problems/bonus-problems/riddles.py -d 1
source source_me.sh && python3 problems/bonus-problems/matching_socks.py -d 5
source source_me.sh && python3 problems/bonus-problems/procedural_puzzles.py -d 5
```

The output is standard `bbq-*-questions.txt`. Mental rotation uses a reference SVG in the setup and four separate SVG image
choices, printed as a lettered `Choices 4` row at the same cube scale. Riddles use FIB; socks and procedural puzzles use NUM, so a printed
Fun Points page can leave an answer blank. The shared `--selftest` flag provides a browser
preview. Generated question files and previews stay out of Git.

## Procedural puzzles

The fourth Fun Points category is procedural: a compact puzzle with a short answer,
inspired by Putnam-style insights, rather than a mathematical proof. The generator
randomly chooses one of six families; four use pigeonhole or worst-case counting.
All use NUM output with an exact whole-number key and the standard BPQ anti-cheat defaults.

| Family | Random data and reasoning target | Key |
| --- | --- | --- |
| Sock pairs | Colors and number of disjoint pairs; analyze the worst unpaired draw | `2 * pairs + colors - 1` |
| Wearable gloves | Left/right counts by color and required pairs; distinguish handedness | Sum of larger handed counts, plus required pairs |
| Sum cards | Distinct numbered cards and target sum; find complementary pairs and the singleton | One more than the maximum safe selection |
| Divisible cards | Distinct cards numbered 1 through a random limit; recognize divisibility chains | `ceil(limit / 2) + 1` |
| Nugget orders | Three pack sizes; combine whole packs to find the largest impossible order | Computed reachable totals, not a two-pack formula |
| River crossings | One-item boat for fox/chicken/grain, or a two-animal boat for a fox with several chickens | 7 for the classic case; `2 * chickens - 1` for the flock |

The target is analysis and planning, imitating the data-first puzzle examples in
[QUESTION_EXEMPLARS.md](../../docs/QUESTION_EXEMPLARS.md). There are no distractors or
proof prompts. Likely mistakes include treating a guarantee as a probability, reusing
a sock in two pairs, ignoring glove handedness, overlooking the unpaired middle card,
assuming two nugget pack sizes, and forgetting return crossings. Neither the method
name nor a worked solution appears in the student prompt.

For example, cards numbered 1-60 require 31 draws to guarantee that one number divides
another; packs of 6, 9 and 20 have 43 as the largest impossible order. These examples
guide the generator, rather than becoming fixed questions on every exam.

Original wording and parameterized variants draw on the classic examples discussed in
[Hani Pajela's pigeonhole article](https://mathramblings.substack.com/p/pigeonhole-principle)
and [the pigeonhole overview](https://en.wikipedia.org/wiki/Pigeonhole_principle).
The glove question explicitly checks left/right matching; several gloves of one hand
alone do not guarantee a wearable pair.

## Authoring contract

- Mental rotation analyzes a chain of equal cubes under rigid rotation in three dimensions.
  Random arm lengths, handedness, orientations, and shuffled objects change the puzzle data.
  Exactly one of A-D matches the reference. A reflection, a changed terminal bend, and a
  shifted bend supply the three distractors. All objects contain the same number of cubes.
- Riddles recall or infer the answer to a randomly selected riddle from the instructor's
  [riddle_bank.yml](../../data/riddle_bank.yml). The starter entries come from the existing Fun Points
  template. This is a small reusable bank, so riddles can repeat.
  An original bottle-green steam locomotive poses the riddle in an editable SVG speech bubble.
  [riddle_train.svg](../../data/riddle_train.svg) defines the train geometry. The generator fills
  the bubble from YAML, preserves verse lines, and expands the bubble for longer entries.
- Socks applies the pigeonhole principle. The random colors and quantities supply the case.
  Every color has at least two socks, so the guaranteed draw is the number of colors plus one.
- The exemplar is the data-first model in
  [QUESTION_EXEMPLARS.md](../../docs/QUESTION_EXEMPLARS.md), using a lean rule and question.
  MC object labels stay alphabetical after the actual objects are shuffled. Shared collection
  applies BPQ's default anti-cheat settings. Image metadata carries geometry, never answer roles.

Example rotation stem, after the figure: "You may rotate the rigid objects in any direction.
A mirror reflection is a different object. Which one of objects A-D matches the reference
after rotation?" The key identifies an object letter. The printed page
uses that letter as an open response instead of adding another ZipGrade row.

## Curating exam riddles

Keep the riddle open-ended. The FIB generator is the BPQ export wrapper, and the printed
page leaves a blank for a handwritten answer. Edit [riddle_bank.yml](../../data/riddle_bank.yml) to
add or retire entries. Selection is random, so membership in this bank determines what
may appear on an exam.

Each entry requires plain-text `question` and a list of acceptable `answers`, with the
preferred answer first. Optional `source`, `reference`, and `notes` fields document
attribution and grading considerations. They stay out of the student question. Use YAML's
`|-` block form to preserve verse lines. The key lists accepted answers; paper responses
still allow instructor judgment for another answer that satisfies every clue.

Choose harder riddles that reward interpreting the clues. Favor a clear intended answer
and a satisfying explanation. Keep required facts in the riddle, rather than requiring
familiarity with a novel. The Blaine pages linked in the bank are discovery references;
the bank contains only the instructor's existing three riddles so far.

## Geometry and drawing contract

The model is a face-connected, unbranched chain of unit cubes with four straight runs.
Cube positions use exact integer Cartesian coordinates. Equality allows translation and
the 24 proper cube rotations, with determinant +1. Reflection has determinant -1 and is
excluded. Canonical comparison rejects duplicate objects and distractors equivalent to
the key. A separate quarter-turn enumeration verifies the keys in tests.

The figure uses an orthographic isometric projection, equal scales for all objects, dark
edges, and three grayscale face values on white. Exposed faces are drawn from back to front.
Selected views show every cube and change the reference viewing direction for the key.
The target and choices have distinct projected cube positions and bend directions when read
from either end of a chain.
The SVG has a stable 660 by 370 viewBox, editable polygon groups, live labels, and a title
and description. Its embed mode is an SVG data image in the BBQ stem. Inspect it at screen
size and at the roughly 6.5-inch width of the printed bonus page.

Original geometry follows the task idea in
[Shepard and Metzler (1971)](https://doi.org/10.1126/science.171.3972.701),
[the mental rotation overview](https://en.wikipedia.org/wiki/Mental_rotation), and
[123test's spatial reasoning examples](https://www.123test.com/spatial-reasoning-test/).
These are classroom puzzles inspired by those examples, with original drawings and shapes.

Construction references consulted locally through the SVG authoring skill were Robertson's
*How to Draw* (2013), "X-Y-Z Coordinate System" and "Drawing boxes in perspective", and
*Mastering SVG* (2018), "viewBox and viewport in SVG". They inform consistent cube axes,
the train's cylinder and wedge construction, face values, and scalable SVG coordinates.
The steam-engine revision also uses Robertson's "Practicing Freehand Ellipses" passage
for the nearly circular boiler door and receding driving wheel.
The train retains the sinister riddle-teller idea from the requested
[Blaine reference](https://darktower.fandom.com/wiki/Blaine_the_Mono), with compact tank-engine
masses loosely informed by [this GWR 5700 photograph](https://commons.wikimedia.org/wiki/File:GWR_Class_5700_No_7752_Pannier_%288062226267%29.jpg).
Its amber-eyed boiler face and solid wedge cowcatcher with forward-sloping bars are original fantasy additions.
The SVG remains a self-contained data image; the riddle renderer preserves its live text,
expanding bubble, and accessible description. Inspect at 780 pixels and at the 624-pixel
print-size preview. SVG Creative Tools supplies the static-SVG validation helper used in review;
it is not a runtime dependency of the generator.
