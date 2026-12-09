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
| [chromosome_banding.py](chromosome_banding.py) and [chromosome_false_color_banding.py](chromosome_false_color_banding.py) | Identify a homolog by comparing grayscale Giemsa or false-color bands across both chromosome arms. |
| [inversion_meiosis.py](inversion_meiosis.py) | Select the two direct crossover products. |
| [unequal_crossover_duplication_meiosis.py](unequal_crossover_duplication_meiosis.py) | Predict both products and their copy counts after a crossover at misaligned tandem-repeat boundaries. |
| [translocation_meiosis_gametes.py](translocation_meiosis_gametes.py) | Select the two gametes produced by the specified segregation pattern in a balanced reciprocal translocation. |
| [robertsonian_gametes.py](robertsonian_gametes.py) | Identify the gamete formed by alternate segregation in a Robertsonian translocation. |
| [letter_translocation_color.py](letter_translocation_color.py) and [letter_translocation_visual.py](letter_translocation_visual.py) | Identify an impossible reciprocal translocation product using colored letters or chromosome rods. |
| [chromosome_alterations_visual.py](chromosome_alterations_visual.py) | Identify deletion, duplication, inversion, and translocation from diagrams. |
| [deletion_gene_mapping.py](deletion_gene_mapping.py) | Use a deletion map and complementation table to determine gene order. |

## Generator settings

- **Inversion meiosis** covers paracentric and pericentric inversions by default. Use `--para-only`
  or `--peri-only` to focus on one type. Students select the two direct products at the crossover
  site marked by an X between the aligned chromatids. Use `-c` / `--num-choices` to set the total
  number of choices (default 5, range 3 to 8).
- **Chromosome alterations** defaults to matching. Use `--mc` to name the alteration shown in
  a diagram, or `--mc --flip` to choose the diagram for a named alteration. Use `--mc --always-two`
  to keep both chromosomes visible in every question.
- **Letter translocations** share `-n` / `--min-chromosome-size` and `-f` / `--min-fragment-size`.
  The defaults are 7 genes per chromosome and 3 per fragment. A four-gene fragment minimum needs
  a chromosome minimum of 8 or 9.
- **Deletion mapping** defaults to Medium difficulty with dictionary words and fill-in-the-blank.
  Choose Easy (`-E`), Medium (`-M`), Rigorous (`-R`), or Bonus (`-b`). Edit `DIFFICULTY_PRESETS` in
  [deletion_gene_mapping.py](deletion_gene_mapping.py) to tune the modes and counts by level.
  Use `--words` or `--random` to override the gene mode and `--mc` or `--fib` to override the
  answer format. Use `-g` for a fixed gene count or `-c` for the number of multiple-choice options.
  Word-mode multiple choice requires enough dictionary anagrams to fill the requested count.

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
