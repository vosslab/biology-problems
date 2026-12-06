# Plan: Share cytogenetic notation logic across five generators

## Goal and context

Share cytogenetic notation rules and correct the existing exercises. Give the sub-band
script its own exercise about reading a location on a chromosome arm.

## Design philosophy

Use plain functions for shared notation rules. Each generator owns its stems,
distractors, command-line options, and `bptools` calls.

## Scope and contracts

Keep the existing script filenames, flags, output names, Blackboard export path,
and random scenario selection. Preserve the disorder YAML schema, custom input,
both question directions, and both mosaic preferences.

## File scope

| File or directory | Intended change |
| --- | --- |
| `problems/inheritance-problems/cytogenetic_notation/` | Add the sibling library and call it from all five scripts. |
| `tests/` | Protect notation, landmark order, and biologically distinct answer keys. |
| `docs/USAGE.md` and `docs/CHANGELOG.md` | Document the module and the changes instructors will see. |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Whole chromosomes | Emit count, sex chromosome complement, and any autosomal change in that order. | Students read observed chromosome counts and complements. |
| 2 | Bands and sub-bands | Read a verified cytoband label such as `4q21.23`. Sample distinct schematic labels for the separate band-order exercise. | Students interpret the parts of a label or compare distance from the centromere. |
| 3 | Rearrangements and disorders | Use verified breakpoints, preserve chromosome-to-breakpoint pairings, describe mosaic cell lines and counts, and filter equivalent choices. | Each item has one defensible answer. |
| 4 | Verification | Run all five generators, both disorder modes and mosaic preferences, the question checker, Blackboard ZIP export, and pytest. | Review representative before-and-after items and check keys independently. |

*Plan created with `vosslab-skills:medium-plan-drafter`.*
