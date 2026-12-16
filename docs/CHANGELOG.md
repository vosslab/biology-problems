# Changelog

## 2027-01-04

### Additions and New Features

- Support `-c/--num-choices` in both letter translocation generators. Choose two to five
  options per question, with five by default.
- Add `--aligned` and `--not-aligned` to `complementary_sequences.py` for fixed strand
  orientations in prime-labeled multiple-choice and fill-in-the-blank questions.
- Add `-c/--num-choices` to `write_pedigree_pattern_matching.py` to set the number of pairs
  per question within the selected inheritance patterns.
- Add `--short-exam` to `three_gene_tetrad_chain.py` for a 10-question worksheet with two
  classification columns filled in. Ask for a full gene order in both worksheet modes.
- Add `--short-exam` to `three_point_testcross_chain.py` for an eight-question exam that supplies
  the frequencies for two named gene pairs and asks students to calculate the frequency for the
  remaining pair. Keep the 11-question quiz as the default.
- Add `--short-exam` to `dihybrid_chi_square_chain.py` for a five-question exam with a filled-in
  statistic, a combined degrees-of-freedom and critical-value question, and four conclusion choices.
- Define `-e/--short-exam` in the shared parser for chain generators that offer an exam mode.

### Behavior or Interface Changes

- Use student names in the two-trait family clues and palette Dark shades for the parental
  and offspring sex labels.
- Use Extra dark tetrad class colors for bold worksheet counts and Dark gray for fixed equation terms.
- Show tetrad chain map distances to one decimal place and keep the correct choices fractional.
- Set ordered-tetrad distance choices at full text size, with selected ascus counts in bold
  and the shared calculations in Dark gray.
- Put the bold tetrad set label and count on one line beneath each ascus illustration.
- Bold the colored gene letters in testcross and tetrad gene-order choices.
- Use Extra dark tetrad-class colors and carry the worksheet's gene colors into gene-order choices.
- Exclude pairs of taxa with similar label colors from the same gene-tree question.
- Match the recessive-phenotype heading size to the card text and reduce the gap below it.
- Use Extra dark accents in cytogenetics questions and color count phrases with their units.
- Lighten gene-tree leaf labels and matching distance-matrix header fills. Darken three label
  text colors and verify that all 26 pairs reach at least 5.74:1 contrast.
- Use Lecture 10 and repository palette accents in cytogenetics banks for cytobands, karyotype
  fields, rearrangement names, and chromosome counts. Keep shared comparison values subdued.
- Use the whole-number distance scenarios for testcross chains. Show the multiplication for
  the expected double-crossover count within the interference question.
- Set the paired degrees-of-freedom and critical-value answers in monospace with an italic
  conjunction in the regular question font.
- Let phenotype cards fill the space beside the progeny table in three-point testcross setups
  and stack the panels in narrow containers.
- Reduce the Fun Points locomotive illustration to 75% of its previous size.
- Connect the smoke to the locomotive chimney and trim the riddle artwork's canvas.
- Widen the Fun Points speech bubble and reduce the space around its text and illustration.
- Give the riddle bubble more of the canvas by reducing the locomotive and narrowing its column.
- Crop mental-rotation SVGs to a shared canvas sized to the projected cubes.
- Use YAML values as numbered prompts and keys as lettered choices by default in YMATCH.
  Keep automatic color on the keys and skip draws with duplicate numbered prompts.
- Use generated matching directions wherever the key and value labels cover the instructions,
  including the Disney Princess and MCU Avengers banks.
- Use keys and values for YAML authoring and clarify how they map to the Disney print layout.
- Document and test the whole-number distance defaults for all four gene-mapping chains.

### Fixes and Maintenance

- Share the student-name sampler through `bptools` so the two-trait generator runs from
  the exam formatter's standalone Python path.
- Write out the four chi-square conclusion choices in the short dihybrid exam, with bold red
  REJECT and bold green FAIL to REJECT.
- State the short dihybrid exam's null hypothesis as an expected 9:3:3:1 ratio in the table's
  phenotype order.
- Let `gene_tree_matches_plus.py` use an explicit `-c/--num-choices` count with any difficulty preset.
- Apply automatic color to YMATCH's lettered choices while preserving authored styling on its
  numbered prompts.

## 2026-12-16

### Fixes and Maintenance

- Give karyotype notation-to-description questions their own export filename so both
  directions can be generated in the same directory.

## 2026-12-15

### Behavior or Interface Changes

- Reduce the vertical whitespace in linear and circular restriction-digest maps.
- Show individual worksheet counts as sums in the tetrad chain distance choices and keep the
  worked cM results.
- Require distinct projected orientations for the mental-rotation target and every choice.
- Use mostly powers of two for offspring phenotype-count distractors, with at most one quarter
  of the distractors containing a factor of three.
- Show fly testcross distances in cM to one decimal place and repeat the two supplied distances
  in the short exam's gene-order question.
- Generate fractional distances in the fly testcross and tetrad chains and show all distance
  choices to two decimal places.
- Keep the supplied map distance equation fixed across tetrad chain choices and vary the
  tetrad counts students must select and tally.
- Use generic monospace styling for allele combinations in testcross chain choices.
- Emphasize the changing counts and weights in gene-mapping chain calculations while retaining
  their worked steps and results. Show the expected double-crossover count as a number in
  interference choices.
- Document the hypothesis-testing and chi-square term colors in the repository palette. Use
  Purple Extra dark for the null hypothesis across the three banks and the shared generator label.
- Share the matching bank's term colors across the chi-square generators and preserve the existing
  conclusion decision colors and worksheet accents.
- Use Dark gray for fixed parts of testcross and tetrad calculations. Show a whole expected
  double-crossover count and one decimal place for interference. Reuse the Lecture 09 tetrad class
  colors in classification labels and distance calculations.
- Space and emphasize the operators and divisors in dihybrid chi-square calculation choices.

## 2026-12-10

### Additions and New Features

- Create `chromosome_alterations_basic.yml` for the four introductory terms and
  `chromosome_alterations_advanced.yml` for inversion and translocation subtypes.
- Add three descriptions per term to the basic chromosome alteration bank.

- Support five choices in `polyploid-monoploid_v_haploid.py` for A-E exams.

- Extend `three_point_testcross_chain.py` with parental and double-crossover pairs,
  recombinant pairs and frequencies for all three gene pairs, gene order, observed
  double crossovers, and interference from one progeny table.

- Add a middle-gene question to `three_gene_tetrad_chain.py`, keyed from the
  worksheet's three pairwise distances.

### Fixes and Maintenance

- Require the sibling QTI checkout and shared library folders in `source_me.sh`.
  Run `cleanpath.py` once, report setup errors, and keep successful setup quiet.

- Restore the English palindrome bank's intentional mixed capitalization, document it in the bank,
  and remove one distractor.

- Load the numbered-card bag and riddle train illustrations from `data/` using the shared
  `bptools.get_repo_data_path()` helper.

- Use 16 px train riddle text and provide a printed answer line in the SVG when requested.
- Align the train riddle answer rule with the bottom of the SVG.
- Fit the train's speech bubble to the wrapped riddle and top-align the text.

- Archive older entries in [CHANGELOG-2026-12a.md](CHANGELOG-2026-12a.md).

- Read the parsed choice count directly in the chi-square table and reciprocal
  translocation generators. Apply the Python function and import conventions to
  the new chain code.

- Resolve inheritance and PubChem imports, the gene-mapping gallery, and pedigree cache paths
  through the shared Git-root helper. Remove redundant path entries in the buffer and ladder
  generators.
- Store the genetic-code reference table in `data/` and keep its existing cached reader.
- Report missing or invalid YAML bank arguments through argparse in the matching and
  multiple-choice statement converters.
- Draw polyploid scenarios randomly by default. Keep explicit deterministic modes for debugging.
- Complete two-gene setup in `TetradMappingClass` and use it to generate the two-gene
  tetrad chain. Share classification labels and map-distance choices between the chains.
- Move the horse coat artwork, pedigree examples, riddle bank, amino acid choices, and PubChem
  lookup list to `data/`. Resolve the listed generator inputs and outputs through the shared
  repository path helpers.
- Remove the tree lookup module's import-time summary.
- Resolve the local audit and index tools' checkout through Git. Set the pedigree probability
  tool's import path in `source_me.sh`.
- Resolve topic classifier paths through the Git root and load prompt YAML as package resources.
  Read existing assignments from the sibling website's `task_files/` directory, including CSVs
  with the website's `section` column.

### Removals and Deprecations

- Remove the unused top-level biochemistry `aminoacidlib.py` and its test. The carbohydrate
  generators use `sugarlib.py` for sugar formulas and Fischer projections.

### Developer Tests and Notes

- Consolidate the tetrad renderer tests around displayed genotypes, set numbers,
  and counts. Remove chromosome layout assertions tied to CSS and arrow glyphs.
- Keep cross-count tests focused on independently enumerated answers and the
  connection between each parent's stem and key. Drop repeated distractor checks
  from the enumeration loop.
- Locate the YAML test inputs with the shared Git-root helper and load dependencies
  through the pytest configuration.
- Replace the legacy output-name test cases and manual global cleanup with one
  check of the generator filename and suffixes.
- Remove the testcross-chain artwork test that checked answer keys only for two-point items.

## 2026-12-09

### Additions and New Features

- Use a compact critical-values reference next to the worked chi-square tables. Support five
  choices for the lab-partner table selection question.

- Ask for each parent's unique gamete count in the shared multigene worksheet.

- Expose the ordered tetrad generator's two-across octad table with `--two-across` and
  enlarge its counts to stay readable on a printed page.

- Name the shared worksheet generator `multigene_cross_counts_chain.py` and accept a custom
  gene count with `-g` or `--num-genes`.

- Add five standalone Genetics Final chain generators for four-gene cross counts, dihybrid
  chi-square, two- and three-point testcrosses, and three-gene tetrads. Write each shared
  setup once in ordered JSON with native MC, MA, and reusable matching keys. Ignore the
  generated `bpq-*-chains.json` files.

- Show rounded addends and calculate totals from unrounded values in the dihybrid chi-square chain.
  [QUESTION_CHAIN_FORMAT.md](QUESTION_CHAIN_FORMAT.md)

- Generate shared question sets for four-gene cross counts, dihybrid chi-square
  inference, and three-gene tetrad classification and map distances.

- Correct deoxyribose spelling and hydroxyl terminology in the DNA-RNA bank.

- Generate ordered two- and three-point testcross question sets from shared progeny counts.

- Rebuild the riddle locomotive in a single low front three-quarter perspective, with a
  projecting two-sided cowcatcher and iron bars that follow its forward slope.

- Generate separate question banks for ploidy, nondisjunction,
  and gamete fusion. Use distinct scenarios in each public bank.

- Replace the riddle monorail with a low frontal bottle-green steam locomotive: amber-eyed
  boiler door, tall flared chimney, visible driving gear, red buffers and open iron cowcatcher.
  Preserve the editable riddle bubble and update its generated accessible description.

- Redraw MONO from a low frontal view with a broad nose, narrow receding side, recessed amber-rimmed headlights and a slatted intake; aim the bubble tail at its mouth.

- Default the Disney bonus matching bank to twelve items.

- Let the print formatter supply the procedural puzzle's single answer prompt;
  remove the redundant whole-number example from its stem.
- Emit separate reference and four MC image choices for mental rotation, preserving a common cube scale.

- Arrange the six dice outcomes in three columns and two rows, keeping each face's
  observed and optional expected counts together in the chi-square questions.
- Introduce the fictional mosaic-plant traits before their genotype keys. Keep the
  two-gene tables simple and place their labels in prose, avoiding caption clipping
  in printed exports; remove the side-by-side layout wrappers.
- Give YAML riddles an original Blaine-inspired monorail and speech bubble, using
  grayscale editable SVG artwork. Preserve verse, expand longer bubbles, supply
  the complete riddle as accessible text, and keep answers outside the illustration.
- Add generated short-answer procedural bonus puzzles: disjoint sock pairs, wearable
  gloves, sum and divisibility cards, nugget orders and river crossings. Favor
  pigeonhole-style insights, compute exact keys, and ask for numbers rather than proofs.
- Use a two-animal boat for multi-chicken river variants, verified by safe-state search;
  a one-animal boat cannot solve the larger flocks. State blind draws without replacement.
- Store the open-ended exam riddles in an editable YAML bank beside the FIB generator.
  Preserve acceptable answers and verse line breaks, and keep source references and
  grading notes out of student questions. Retain the three existing template riddles.
- Add `problems/bonus-problems/` for nonmatching Fun Points generators, keeping Disney
  and other matching content in the matching banks.
- Generate original Shepard-Metzler-style mental rotation puzzles as editable SVG cube
  chains with four MC objects. Vary geometry, handedness, views, and object order.
  Reject reflected or altered objects equivalent to the key, and verify keys independently
  with quarter-turn enumeration. Use equal cube counts and readable grayscale faces.
- Move the instructor's three existing riddles and matching-pair sock puzzle into standard
  BPQ FIB and NUM generators. Vary sock colors and counts, with answers from four to six.

### Fixes and Maintenance

- Offer five choices for balanced reciprocal-translocation meiosis questions while
  retaining both correct gametes.

- Alternate wide Robertsonian gamete diagrams with short diagrams for two-column print layouts.

- Group paired chromosome rods into a single figure for each alteration matching choice.

- Enlarge deletion-map and complementation table labels and keep both panels together
  when captured for print.

- Place the source chromosomes side by side in the reciprocal translocation question.
  Show the original and rearranged chromosomes side by side with a direction arrow.

- Place the ascus panel to the left of the data table in the two- and three-gene tetrad chains.
- Add a linked two-gene chain for tetrad classification, linkage, and map distance.

- Illustrate the numbered-card sum puzzle with an editable SVG of the drawstring bag.

- Remove the example-answer instruction from the bonus riddle.

- Use monospace numerical choices and round displayed dihybrid chi-square calculations to two
  decimal places. Draw counts with distinct choices at that precision.

- Tighten operator spacing in the dihybrid chi-square calculation choices for print.

- Color family roles and disorder names in the combined-inheritance variation. Use plain
  text for background details and unaffected phenotypes.

- Enlarge the lethal-allele genotype and outcome table for print.

- Restore the illustrated phenotype keys in both testcross chains, size their labels for print,
  and carry their allele colors into the two-point parental and recombinant choices. Remove the
  conditional-frequency item from the two-point chain.

- Restore the map-distance formula and matching instructions from the original tetrad worksheet.

- Enlarge the labels in the metabolic epistasis pathway diagrams to match the answer tables.

- Widen monohybrid Punnett-square cells and use purple and white genotype fills with Atkinson Mono.

- Mark Chargaff answer choices as monospace in the generator and align their percentage columns.

- Use thicker, darker grid lines in DNA sequence tables so nucleotide cells stay visible in print.

- Enlarge the labels and genotype text in the metabolic epistasis Punnett-square choices.

- Choose distinct topologies for tree-matching distractors and retain the requested choice count.

- Clarify the three-gene unordered tetrad distance question and print its worked choices inline.

- Strengthen Pascal's triangle cell borders for print and keep the choose notation on one line.

- Reduce bold in chi-square statement choices to comparisons, negations, and compact symbols.

- Put mosaic-plant trait labels in the table header cells and omit the redundant parent-cross title.

- Align linear digest ticks with the DNA and equalize blood-test wells. Separate gel
  bands, enlarge Punnett and assortment tables, and strengthen assortment rules.
  Pair related phenotype and cross tables and shorten epistasis choice captions.
  Offer sex-linked-only pedigree draws.

- Document the cytogenetic notation and chromosome-count generators in their folder README.

- Soften the boundaries between bands in visual Giemsa questions and retain the band intensities
  and centromere outlines.

- Give every cytogenetics generator a task-specific filename with the short `cyto_` prefix.

- Remove the exposed far tank from the riddle train silhouette and shade the boiler door,
  rim and buffers with a common upper-left light.

- Draw false-color Giemsa diagrams from the same band patterns as the grayscale diagrams.
- Avoid repeated karyotype prompts in the mixed aneuploidy bank and keep targeted trisomy
  selections available for individual quiz items.

- Label the multicolor chromosome diagrams as false color in the generator and its documentation.
