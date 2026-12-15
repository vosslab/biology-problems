# BPQ question chain format

Use a question chain when several independently graded questions refer to one scenario, such as a
cross, a progeny table, or a chi-square calculation. Chain JSON is the generator output for
Exam Formatting Tools. Generate the scenario once in `make_chain()` and return its setup
and all parts in the order students should see them.

## Write a generator

Import `QuestionChain`, `MatchingPart`, and `collect_and_write_chains` from
[bpq_chains/writer.py](../bpq_chains/writer.py). Use the usual BPQ item builders for multiple
choice and multiple answer. For matching, supply the prompts, a shared choice bank, and one
zero-based choice index per prompt. Reuse an index when the same choice answers multiple prompts.

Use an inline `font-family: monospace` style for genotypes and other text that needs
fixed-width alignment. Exam Formatting Tools selects the typefaces when it renders the exam.

`bptools.formatBB_MA_Question` requires at least three choices and defaults to at least two
correct answers and at least one distractor. The JSON contract accepts one or more distinct
correct indices and a minimum of two choices.

This complete example uses a fixed cross. A randomized generator draws its scenario inside
`make_chain()` and computes every answer from that draw.

```python
#!/usr/bin/env python3
import bptools
from bpq_chains.writer import MatchingPart, QuestionChain, collect_and_write_chains


def make_chain() -> QuestionChain:
	setup = '<p>Two Bb plants are crossed. B is completely dominant to b.</p>'
	allele_count = bptools.formatBB_MC_Question(
		1, '<p>How many B alleles does each parent carry?</p>', ['0', '1', '2'], '1',
	)
	phenotypes = MatchingPart(
		stem_html='<p>Match each offspring genotype to its phenotype.</p>',
		prompts_html=['BB', 'Bb', 'bb'],
		choices_html=['Dominant phenotype', 'Recessive phenotype'],
		answer_indices=[0, 0, 1],
	)
	return QuestionChain(setup, [allele_count, phenotypes])


if __name__ == '__main__':
	collect_and_write_chains(make_chain)
```

## Generate chains

Run a chain generator from a sourced BPQ environment.

```bash
source source_me.sh && python3 problems/chi_square/dihybrid_chi_square_chain.py -d 3 -x 2
```

`-d` requests complete chains and defaults to one. The optional `-x` caps the number of
complete chains. Counts must be positive integers. The example writes two chains to
`bpq-dihybrid_chi_square_chain-chains.json` in the current directory. A successful rerun
replaces that file.

Pass `-g 5` or `--num-genes 5` to `multigene_cross_counts_chain.py` for a five-gene worksheet.
The generator defaults to four genes. The Genetics Final task passes `-g 6`.

Use `-e` or `--short-exam` on chain generators that offer a short exam.
Generators enable this option by passing `short_exam_help` to `make_chain_parser()`.

Both fly testcross chains and both tetrad chains use fractional distance answers.
Fly testcross choices show map distances in cM to one decimal place. Tetrad choices use two.

The short exam from `three_gene_tetrad_chain.py` has 10 questions.
The worksheet fills in the tetrad classes for two gene pairs and asks students to classify the
six sets for the remaining pair, calculate all three distances, and identify the full gene order.
The default worksheet asks for all 18 classifications and has 22 questions.

The default `three_point_testcross_chain.py` worksheet is the 11-question quiz. The eight-question
exam supplies the map distances for two named gene pairs and repeats them in the gene-order
question. Students identify recombinant pairs, calculate the distance for the remaining gene
pair, and count the observed double-crossover offspring. Both versions show the calculation for
the expected double-crossover count in the interference question.

The `dihybrid_chi_square_chain.py` short exam has five questions. Students
choose the null hypothesis, calculate one row contribution, find the degrees of freedom and
critical value together, select the p-value interval, and draw the conclusion. The table supplies
the total chi-square statistic. The default quiz has eight questions.

## Read the artifact

The UTF-8 JSON root object has `schema_version` set to `1` and an ordered array named `chains`.
Each chain object carries nonblank `setup_html` and an ordered `parts` array of at least two parts.
The setup may contain prose, tables, or images.

| Part field | Meaning |
| --- | --- |
| `kind` | `MC` for multiple choice, `MA` for multiple answer, or `MATCH` for matching. |
| `stem_html` | Nonblank HTML for the individual question. |
| `choices_html` | At least two nonblank HTML choices in display order. |
| `answer_indices` | Zero-based positions in `choices_html`. MC has one index. MA has one or more distinct indices. MATCH has one index per prompt, in prompt order, and may repeat an index. |
| `prompts_html` | MATCH only. At least two nonblank HTML prompts in display order. |

The exam task importer detects chain JSON from the output file and imports one complete chain
per selected CSV row.
