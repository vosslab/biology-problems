# Chromosome visualization questions

These generators make randomized genetics questions for instructors. Students read chromosome
diagrams or complementation results to identify rearrangements, select gametes, or map genes.

In an inversion question, white zigzags bracket the inversion on the lower homolog. The prompt
asks students to identify either the direct crossover products or the chromosomes that can reach
gametes intact.

<!-- screenshots:begin (managed by screenshot-docs) -->
<!-- screenshots:end -->

## Quick start

Run from the repository root after setting up the Python environment. [INSTALL.md](../../../docs/INSTALL.md)

```bash
source source_me.sh && python3 problems/inheritance-problems/chromosome_visuals/inversion_meiosis.py -d 5 --selftest
```

This writes `bbq-inversion_meiosis-questions.txt` with five questions and
`selftest-inversion_meiosis.html` with one question you can try in a browser. The BBQ file uses
inline HTML.

## Common settings

- `-d N` generates N questions. Use `-x N` to cap the number written.
- `--selftest` saves a one-question preview. `-O` also opens it in the default browser.
- `-B` adds a Blackboard pool ZIP. `-B -I` packages tables as PNGs in that ZIP. Use `-Z` with
  image export to change the pixel scale from its default of 4.

## Choose a generator

| Generator | What students do |
| --- | --- |
| [inversion_meiosis.py](inversion_meiosis.py) | Select gamete chromosomes or direct crossover products. |
| [translocation_meiosis_gametes.py](translocation_meiosis_gametes.py) | Select the two gametes produced by the specified segregation pattern in a balanced reciprocal translocation. |
| [robertsonian_gametes.py](robertsonian_gametes.py) | Identify the gamete formed by alternate segregation in a Robertsonian translocation. |
| [letter_translocation_color.py](letter_translocation_color.py) and [letter_translocation_visual.py](letter_translocation_visual.py) | Identify an impossible reciprocal translocation product using colored letters or chromosome rods. |
| [chromosome_alterations_visual.py](chromosome_alterations_visual.py) | Identify deletion, duplication, inversion, and translocation from diagrams. |
| [deletion_gene_mapping.py](deletion_gene_mapping.py) | Use a deletion map and complementation table to determine gene order. |

## Generator settings

- **Inversion meiosis** covers paracentric and pericentric inversions by default. Use `--para-only`
  or `--peri-only` to focus on one type. Both options include gamete and direct crossover prompts.
- **Chromosome alterations** defaults to matching. Use `--mc` to name the alteration shown in
  a diagram, or `--mc --flip` to choose the diagram for a named alteration. Use `--mc --always-two`
  to keep both chromosomes visible in every question.
- **Letter translocations** share `-n` / `--min-chromosome-size` and `-f` / `--min-fragment-size`.
  The defaults are 7 genes per chromosome and 3 per fragment. A four-gene fragment minimum needs
  a chromosome minimum of 8 or 9.
- **Deletion mapping** defaults to multiple choice, random gene letters, and Medium difficulty.
  Use `--fib` for fill-in-the-blank and `-W` / `--words` for dictionary words. The `--easy`,
  `--medium`, and `--rigorous` presets use 4, 5, and 6 genes respectively. Medium word questions
  mix five- and six-letter words. Use `-g` / `--num-genes` for a fixed count. Multiple choice uses
  five choices by default and six on Rigorous. Use `-c` / `--num-choices` to request a different
  count. Word questions require enough dictionary anagrams to fill that count.

The deletion launcher keeps the published `deletion_mutant_random` and `deletion_mutant_words`
bank filenames.

The reciprocal and Robertsonian gamete generators use the common settings.

The older deletion questions list the genes uncovered by each deletion and offer a first-gene
hint on Easy. [legacy_deletion_random.py](legacy_scripts/legacy_deletion_random.py)
and [legacy_deletion_words.py](legacy_scripts/legacy_deletion_words.py)

## Shared libraries

- HTML chromosome rods, centromeres, telomeres, textures, and junction marks. [visuallib.py](chromosome_lib/visuallib.py)
- Proportional drawings of numbered human chromosomes. [translocationlib.py](chromosome_lib/translocationlib.py)
- Lettered fragments, orientation, and reciprocal exchange products. [lettertranslib.py](chromosome_lib/lettertranslib.py)
- Deletion scenarios and complementation questions. [deletionlib.py](chromosome_lib/deletionlib.py)
- Dictionary words and anagram choices. [deletionwordlib.py](chromosome_lib/deletionwordlib.py)
- Legacy deletion prompts, teaching steps, hints, and grading. [legacydeletionlib.py](chromosome_lib/legacydeletionlib.py)

See the repository usage guide for more examples and export options. [USAGE.md](../../../docs/USAGE.md)
