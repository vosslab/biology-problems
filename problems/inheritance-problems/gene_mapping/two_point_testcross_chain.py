#!/usr/bin/env python3
"""Generate linked questions from a two-point fruit fly testcross."""

# Local repo modules
import bptools
import bpq_chains.writer
import flies_shared_testcross
import gene_map_class_lib
import testcross_chain_lib


def conditional_question(cross: gene_map_class_lib.GeneMappingClass) -> bptools.item_types.MC:
	"""Ask for the observed frequency within offspring with one wildtype trait."""
	counts = cross.genotype_counts
	first, second = cross.gene_letters_str
	mutant = counts['+' + second]
	wild = counts['++']
	conditioned_total = mutant + wild
	calculations = (
		(mutant, conditioned_total),
		(mutant, cross.progeny_count_int),  # Uses all offspring as the denominator.
		(mutant, mutant + counts[first + second]),  # Conditions on the second trait.
		(wild, conditioned_total),  # Counts the other class within the same group.
	)
	choices_by_percent = {}
	for count, total in calculations:
		percent = round(100 * count / total, 2)
		choices_by_percent.setdefault(
			percent, f'{count:,} &divide; {total:,} &times; 100 &asymp; {percent:.2f}%')
	answer = choices_by_percent[round(100 * mutant / conditioned_total, 2)]
	choices = [choices_by_percent[percent] for percent in sorted(choices_by_percent)]
	stem = (
		f'<p>Among offspring with the wildtype phenotype for gene <i>{first.upper()}</i>, '
		f'what percentage show the recessive phenotype for gene <i>{second.upper()}</i>?</p>'
	)
	return bptools.formatBB_MC_Question(3, stem, choices, answer)


def make_chain() -> bpq_chains.writer.QuestionChain:
	"""Draw one cross for all five questions."""
	cross = testcross_chain_lib.draw_cross(2)
	first, second = cross.gene_letters_str.upper()
	parents = cross.parental_genotypes_tuple
	phase = 'cis' if '++' in parents else 'trans'
	genotypes = sorted(cross.genotype_counts, reverse=True)
	recombinants = [genotype for genotype in genotypes if genotype not in parents]
	stem = (
		f'<p>Were the recessive alleles for genes <i>{first}</i> and <i>{second}</i> '
		'in <i>cis</i> or <i>trans</i> in the heterozygous female?</p>'
	)
	parts = [
		bptools.formatBB_MC_Question(1, stem, ['cis', 'trans'], phase),
		flies_shared_testcross.distance_question(2, cross, tuple(cross.gene_letters_str)),
		conditional_question(cross),
		bptools.formatBB_MA_Question(4, '<p>Which offspring classes carry parental allele '
			'combinations from the heterozygous female? Choose two answers.</p>',
			genotypes, list(parents)),
		bptools.formatBB_MA_Question(5, '<p>Which offspring classes carry recombinant allele '
			'combinations from the heterozygous female? Choose two answers.</p>',
			genotypes, recombinants),
	]
	return bpq_chains.writer.QuestionChain(testcross_chain_lib.setup_html(cross), parts)


def main() -> None:
	"""Write one or more complete two-point chains."""
	bpq_chains.writer.collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
