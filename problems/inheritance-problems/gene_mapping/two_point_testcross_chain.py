#!/usr/bin/env python3
"""Generate linked questions from a two-point fruit fly testcross."""

# Local repo modules
import bptools
import bpq_chains.writer
import flies_shared_testcross
import testcross_chain_lib


def genotype_choice(genotype: str, dark_colors: list, light_colors: list) -> str:
	"""Use the progeny table's locus colors and allele symbols in the choice."""
	alleles = []
	for allele, dark, light in zip(genotype, dark_colors, light_colors, strict=True):
		style = f'color: #{dark}; background-color: #f8f8f8;' if allele == '+' else (
			f'color: #000000; background-color: #{light};')
		alleles.append(f'<span style="{style}">{allele}</span>')
	return '<code>' + ''.join(alleles) + '</code>'


def make_chain() -> bpq_chains.writer.QuestionChain:
	"""Draw one cross for the four standard mapping questions."""
	cross = testcross_chain_lib.draw_cross(2)
	first, second = cross.gene_letters_str.upper()
	parents = cross.parental_genotypes_tuple
	phase = 'cis' if '++' in parents else 'trans'
	choices_by_genotype = {
		genotype: genotype_choice(genotype, cross.dark_colors, cross.light_colors)
		for genotype in sorted(cross.genotype_counts, reverse=True)
	}
	choices = list(choices_by_genotype.values())
	parental = [choices_by_genotype[genotype] for genotype in parents]
	recombinant = [choice for genotype, choice in choices_by_genotype.items()
		if genotype not in parents]
	stem = (
		f'<p>Were the recessive alleles for genes <i>{first}</i> and <i>{second}</i> '
		'in <i>cis</i> or <i>trans</i> in the heterozygous female?</p>'
	)
	parts = [
		bptools.formatBB_MC_Question(1, stem, ['cis', 'trans'], phase),
		flies_shared_testcross.distance_question(2, cross, tuple(cross.gene_letters_str)),
		bptools.formatBB_MA_Question(3, '<p>Which offspring classes carry parental allele '
			'combinations from the heterozygous female? Choose two answers.</p>',
			choices, parental),
		bptools.formatBB_MA_Question(4, '<p>Which offspring classes carry recombinant allele '
			'combinations from the heterozygous female? Choose two answers.</p>',
			choices, recombinant),
	]
	return bpq_chains.writer.QuestionChain(testcross_chain_lib.setup_html(cross), parts)


def main() -> None:
	"""Write one or more complete two-point chains."""
	bpq_chains.writer.collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
