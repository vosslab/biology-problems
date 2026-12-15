#!/usr/bin/env python3
"""Generate one testcross and the ordered questions that use its counts."""

import random

import bptools
import gene_map_class_lib


def distance_question(number: int, cross: object, pair: tuple, setup: str = '', *,
		emphasize_counts: bool = False) -> object:
	"""Reuse BPQ's count-selection choices for an interval."""
	first, second = sorted(gene.upper() for gene in pair)
	stem = f'<p>What is the map distance between genes <i>{first}</i> and <i>{second}</i>?</p>'
	choices, answer = cross.make_choices(pair, num_choices=5, emphasize_counts=emphasize_counts)
	return bptools.formatBB_MC_Question(number, setup + stem, choices, answer)


def conditional_question(cross: object) -> object:
	"""Ask for an observed frequency within the offspring with one wild-type trait."""
	counts = cross.genotype_counts
	first, second = cross.gene_letters_str
	mutant = counts['+' + second]
	wild = counts['++']
	conditioned_total = mutant + wild
	methods = [
		(mutant, conditioned_total),  # Conditional frequency.
		(mutant, cross.progeny_count_int),  # Use all offspring as the denominator.
		(mutant, mutant + counts[first + second]),  # Condition on the other trait.
		(wild, conditioned_total),  # Count the other class in the same group.
	]
	choices_by_value = {}
	for count, total in methods:
		value = f'{100 * count / total:.2f}'
		choices_by_value.setdefault(
			value, f'{count:,} &divide; {total:,} &times; 100 &asymp; {value}%')
	answer = next(iter(choices_by_value.values()))
	choices = [choices_by_value[value] for value in sorted(choices_by_value, key=float)]
	stem = (f'<p>Among offspring with the wild-type phenotype for gene <i>{first.upper()}</i>, '
		f'what percentage show the recessive phenotype for gene <i>{second.upper()}</i>?</p>')
	return bptools.formatBB_MC_Question(3, stem, choices, answer)


def make_questions(num_genes: int) -> list:
	"""Draw the progeny counts once and emit the setup before the first part."""
	for _ in range(100):
		cross = gene_map_class_lib.GeneMappingClass(num_genes)
		cross.question_type = 'mc'
		cross.setup_question()
		counts = cross.genotype_counts
		ranked = sorted(counts, key=counts.get)
		if (set(ranked[-2:]) == set(cross.parental_genotypes_tuple)
				and counts[ranked[-2]] > counts[ranked[-3]]):
			break
	else:
		raise ValueError('Could not draw a testcross with two identifiable parental classes')
	loci = ', '.join(f'<i>{gene.upper()}</i>' for gene in cross.gene_letters_str)
	setup = (f'<p>A female fruit fly heterozygous for genes {loci} was crossed with '
		'a male homozygous recessive at all of those loci. The offspring reveal the '
		'allele combinations in the female gametes. A plus sign denotes a wild-type allele.</p>'
		+ cross.get_progeny_html_table())
	if num_genes == 3:
		order = cross.gene_order_str
		pairs = [tuple(order[:2]), tuple(order[1:])]
		random.shuffle(pairs)
		return [distance_question(1, cross, pairs[0], setup), distance_question(2, cross, pairs[1])]

	first, second = cross.gene_letters_str.upper()
	stem = (f'<p>Were the recessive alleles for <i>{first}</i> and <i>{second}</i> '
		'in <i>cis</i> or <i>trans</i> in the heterozygous female?</p>')
	parents = cross.parental_genotypes_tuple
	phase = 'cis' if '++' in parents else 'trans'
	genotypes = sorted(cross.genotype_counts, reverse=True)
	recombinants = [genotype for genotype in genotypes if genotype not in parents]
	return [
		bptools.formatBB_MC_Question(1, setup + stem, ['cis', 'trans'], phase),
		distance_question(2, cross, tuple(cross.gene_letters_str)),
		conditional_question(cross),
		bptools.formatBB_MA_Question(4, '<p>Which two offspring classes represent the parental '
			'combinations? Select two.</p>', genotypes, list(parents)),
		bptools.formatBB_MA_Question(5, '<p>Which two offspring classes represent recombinant '
			'combinations? Select two.</p>', genotypes, recombinants),
	]


def main() -> None:
	parser = bptools.make_arg_parser(description=__doc__)
	parser.add_argument('--genes', type=int, choices=(2, 3), required=True)
	parser.set_defaults(duplicates=None)
	args = parser.parse_args()
	questions = make_questions(args.genes)
	if args.duplicates is None:
		args.duplicates = len(questions)

	def write_question(number: int, _args: object) -> object | None:
		return questions[number - 1] if number <= len(questions) else None

	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile('MC'))


if __name__ == '__main__':
	main()
