# BPQ question chain format

Use a question chain when several independently graded questions refer to one scenario, such as a
cross, a progeny table, or a chi-square calculation. Generate the scenario once in `make_chain()`.
Return its setup and all parts in the order students should see them.

## Write a generator

Import `QuestionChain`, `MatchingPart`, and `collect_and_write_chains` from
[bpq_chains/writer.py](../bpq_chains/writer.py). Use the usual BPQ item builders for multiple
choice and multiple answer. For matching, supply the prompts, a shared choice bank, and one
zero-based choice index per prompt. Reuse an index when the same choice answers multiple prompts.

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

The exam task importer requests one chain per selected CSV row. Use `generator_format=chain`
on that row and leave `group_size` blank.
