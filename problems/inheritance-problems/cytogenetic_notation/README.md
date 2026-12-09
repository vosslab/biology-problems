# Cytogenetic notation and chromosome counts

These generators build practice banks for genetics instructors. Each bank tests one task in reading
cytoband labels, interpreting karyotypes, or reasoning from chromosome counts.

## Read chromosome notation

| Generator | What students do |
| --- | --- |
| [cyto_band_label_parts.py](cyto_band_label_parts.py) | Read the region, band, sub-band, and subdivision in a label such as `4q21.23`. |
| [cyto_band_proximity.py](cyto_band_proximity.py) | Compare cytoband positions relative to the centromere. |
| [cyto_aneuploidy_karyotype.py](cyto_aneuploidy_karyotype.py) | Interpret whole-chromosome gains and losses and read sex chromosome complements. |
| [cyto_rearrangement_karyotypes.py](cyto_rearrangement_karyotypes.py) | Interpret structural rearrangement notation. |
| [cyto_disorder_karyotypes.py](cyto_disorder_karyotypes.py) | Translate between karyotypes and descriptions of chromosomal disorders. |

These five generators share parsing and formatting helpers.
[cyto_notation_lib.py](cyto_notation_lib.py)

The disorder generator loads its catalog from the repository data directory.
[cytogenetic_disorders.yml](../../../data/cytogenetic_disorders.yml)

## Reason from chromosome counts

| Generator | What students do |
| --- | --- |
| [cyto_aneuploidy_vs_polyploidy.py](cyto_aneuploidy_vs_polyploidy.py) | Distinguish a gain or loss of individual chromosomes from a change in whole sets. |
| [cyto_nondisjunction_from_gamete_counts.py](cyto_nondisjunction_from_gamete_counts.py) | Infer which chromosomes or chromatids failed to separate from the counts of four gametes. |
| [cyto_gamete_fusion_zygote_count.py](cyto_gamete_fusion_zygote_count.py) | Predict the chromosome count after an aneuploid gamete fuses with a normal gamete. |

## Run a generator

From the repository root, generate five nondisjunction questions and a one-question browser preview.
[INSTALL.md](../../../docs/INSTALL.md)

```bash
source source_me.sh && python3 problems/inheritance-problems/cytogenetic_notation/cyto_nondisjunction_from_gamete_counts.py -d 5 --selftest
```

The command writes `bbq-cyto_nondisjunction_from_gamete_counts-questions.txt` and
`selftest-cyto_nondisjunction_from_gamete_counts.html` in the working directory.

For a 50-question whole-chromosome aneuploidy bank, run `cyto_aneuploidy_karyotype.py` with
`-d 50` and its default `mixed` scenario. The trisomy-specific scenarios target individual quiz
items.

See the repository guide for export options and notation conventions. [USAGE.md](../../../docs/USAGE.md#cytogenetic-notation-questions)

Find grayscale and false-color Giemsa homolog matching with the visual chromosome generators.
[chromosome_visuals/README.md](../chromosome_visuals/README.md)
