# Showcase Selection

## Recommended Main Cases

- `p02` lunar chess
  - Best example for realism-aware control and memory reuse.
  - Show baseline vs early risk-aware vs refined risk-aware if slide space allows.
  - Talking point: oversized Earth and unrealistic chessboard were fixed through targeted constraints plus memory.

- `p04` robot, umbrella, cat
  - Best example for attribute binding and side-by-side grounding.
  - Talking point: umbrella ownership, glasses binding, and subject pairing are clearer in the optimized branch.

- `p09` young mage with floating lantern
  - Best example for implementation refinement.
  - Talking point: earlier recall missed the lantern case; after fixing the trigger and simplifying prompt format, the optimized result became more faithful.

- `p03` crystal arch and boat
  - Clean example for explicit spatial relation control.
  - Talking point: the `beneath` relation becomes easier to read.

- `p08` cyberpunk motorcyclist
  - Strong example for subject readability.
  - Talking point: the optimized branch keeps the motorcyclist visible while preserving the rainy neon city scene.

- `p11` girl with kite and boy with backpack
  - Strong multi-entity binding example.
  - Talking point: the girl, kite, boy, yellow sweater, and green backpack remain correctly assigned.

- `p12` perfume advertisement
  - Useful layout-sensitive success case in the final run.
  - Talking point: the optimized branch centers the bottle more directly and keeps flowers behind it with clearer marble reflections.

## Recommended Partial / Failure Cases

- `p01` rainy cafe fox
  - Good example of a meaningful but incomplete fix.
  - Talking point: indoor-outdoor boundary becomes cleaner, but baseline still feels warmer and more natural.

- `p05` floating tree city
  - Good example showing that explicit control does not always improve scale and atmosphere.
  - Talking point: baseline has richer fantasy-city detail and a stronger sense of grandeur.

- `p06` Kyoto travel poster
  - Good example where direct prompting remains visually disciplined.
  - Talking point: baseline has cleaner typography hierarchy and stronger poster readability.
