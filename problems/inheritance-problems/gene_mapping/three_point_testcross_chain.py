#!/usr/bin/env python3
"""Build a complete three-point fruit fly testcross worksheet from one draw."""

# Standard Library
import random
import fractions
import itertools

# Local Repo Modules
import bptools
import bpq_chains.writer
import gene_map_class_lib
import genemaplib
import testcross_chain_lib


#============================================
def gene_label(gene: str, cross: gene_map_class_lib.GeneMappingClass) -> str:
	"""Render the gene symbol in the matching progeny-table color."""
	color = cross.dark_colors[cross.gene_letters_str.index(gene)]
	return f'<span style="color: #{color};">{gene.upper()}</span>'


#============================================
def frequency_choice(counts: list[int], total: int) -> str:
	"""Show the contributing counts and the rounded recombination percentage."""
	numerator = '+'.join(f'{count:,}' for count in counts)
	frequency = fractions.Fraction(100 * sum(counts), total)
	value = round(frequency, 2)
	percent = f'{float(value):.2f}'.rstrip('0').rstrip('.')
	relation = '=' if frequency == value else '&asymp;'
	return f'({numerator})/{total:,} &times; 100 {relation} {percent}%'


#============================================
def frequency_question(number: int, stem: str, counts: list[int],
		count_options: list[list[int]], total: int) -> bptools.item_types.MC:
	"""Show distinct calculations in order of their recombination frequencies."""
	options = {sum(values): frequency_choice(values, total) for values in count_options}
	answer = frequency_choice(counts, total)
	options[sum(counts)] = answer
	return bptools.formatBB_MC_Question(number, stem, [options[value] for value in sorted(options)], answer)


#============================================
def interference_question(number: int, observed: int, expected: fractions.Fraction,
		single_class: int, single_crossovers: int, total: int, *,
		interval_rates: tuple[fractions.Fraction, fractions.Fraction] | None = None) -> bptools.item_types.MC:
	"""Test interference once, across the two intervals between the outside genes."""
	if interval_rates is None:
		expected_text = f'{float(expected):,.2f}'.rstrip('0').rstrip('.')
		premise = (
			'If crossing over in the two adjacent intervals occurs independently, '
			f'the expected number of double-crossover offspring is {expected_text}. '
		)
	else:
		first, second = (f'{float(rate):g}' for rate in interval_rates)
		expected_text = f'({total:,} &times; {first} &times; {second})'
		premise = ('Use the two shorter recombination frequencies to estimate the double-crossover '
			'count expected if crossing over occurs independently in the adjacent intervals. ')
	observed_text = f'{observed:,}'
	values = (
		(1 - observed / expected, f'1 &ndash; ({observed_text}/{expected_text})'),
		(single_class / expected, f'{single_class:,}/{expected_text}'),
		(1 - single_class / expected, f'1 &ndash; ({single_class:,}/{expected_text})'),
		(1 - single_crossovers / expected, f'1 &ndash; ({single_crossovers:,}/{expected_text})'),
		(1 - fractions.Fraction(single_crossovers, total), f'1 &ndash; ({single_crossovers:,}/{total:,})'),
	)
	choices = {}
	for value, calculation in values:
		percentage = f'{float(100 * value):.2f}'.rstrip('0').rstrip('.')
		choices.setdefault(percentage, f'{calculation} &asymp; {percentage}%')
	options = list(choices.values())[:4]
	answer = options[0]
	random.shuffle(options)
	stem = f'<p>{premise}Which calculation gives the crossover interference across these intervals?</p>'
	return bptools.formatBB_MC_Question(number, stem, options, answer)


#============================================
def make_chain(short_exam: bool = False) -> bpq_chains.writer.QuestionChain:
	"""Classify progeny and use recombination frequencies to map the same cross."""
	cross = testcross_chain_lib.draw_cross(3)
	genes, order, counts = cross.gene_letters_str, cross.gene_order_str, cross.genotype_counts
	total = cross.progeny_count_int
	pairs = sorted({tuple(sorted((genotype, genemaplib.invert_genotype(genotype, genes))))
		for genotype in counts})
	labels = {
		pair: ' / '.join(testcross_chain_lib.genotype_choice(genotype, cross.dark_colors, cross.light_colors)
			for genotype in pair)
		for pair in pairs
	}
	parents = tuple(sorted(cross.parental_genotypes_tuple))
	doubles = tuple(sorted(sorted(counts, key=counts.get)[:2]))
	dco_count = sum(counts[genotype] for genotype in doubles)
	pair_choices = list(labels.values())
	random.shuffle(pair_choices)
	parts = [bptools.formatBB_MC_Question(1, '<p>Which pair represents the parental types?</p>',
		pair_choices, labels[parents])]
	if not short_exam:
		parts.append(bptools.formatBB_MC_Question(2, '<p>Which pair represents the double crossovers?</p>',
			pair_choices, labels[doubles]))

	recombinants = {pair: cross.get_all_recombinants_for_gene_pair(pair)
		for pair in itertools.combinations(genes, 2)}
	recombinant_counts = {pair: [counts[genotype] for genotype in sorted(genotypes)]
		for pair, genotypes in recombinants.items()}
	left, right = (tuple(sorted(pair)) for pair in (order[:2], order[1:]))
	left_counts, right_counts = recombinant_counts[left], recombinant_counts[right]
	combined = [sum(left_counts), sum(right_counts)]
	count_options = [*recombinant_counts.values(), combined]
	for pair, genotypes in recombinants.items():
		first, second = (gene_label(gene, cross) for gene in pair)
		gene_pair = f'{first} and {second}'
		answers = [label for reciprocal, label in labels.items() if reciprocal[0] in genotypes]
		parts.append(bptools.formatBB_MA_Question(len(parts) + 1,
			f'<p>Which two pairs are recombinant for genes {gene_pair}? Choose two answers.</p>',
			pair_choices, answers))
		if not short_exam:
			stem = f'<p>Which calculation gives the recombination frequency between genes {gene_pair}?</p>'
			parts.append(frequency_question(len(parts) + 1, stem, recombinant_counts[pair], count_options, total))
	if short_exam:
		outside_counts = recombinant_counts[tuple(sorted(order[::2]))]
		options = [
			outside_counts,
			outside_counts[:-1], # Omit one recombinant genotype.
			[*outside_counts, dco_count], # Include double crossovers once.
			combined, # Add the two shorter frequencies, counting double crossovers twice.
		]
		stem = '<p>Which calculation gives the largest of the three pairwise recombination frequencies?</p>'
		parts.append(frequency_question(len(parts) + 1, stem, outside_counts, options, total))

	orders = {''.join(letters): ' &ndash; '.join(gene_label(gene, cross) for gene in letters)
		for letters in itertools.permutations(genes) if letters[0] < letters[-1]}
	canonical_order = min(order, order[::-1])
	parts.append(bptools.formatBB_MC_Question(len(parts) + 1, '<p>Which gene order fits the data?</p>',
		list(orders.values()), orders[canonical_order]))

	count_choices = {counts[genotype]: f'{counts[genotype]:,}' for genotype in doubles}
	for pair in pairs:
		if pair == parents:
			continue
		first, second = (counts[genotype] for genotype in pair)
		count_choices[first + second] = f'{first:,}+{second:,} = {first + second:,}'
	parts.append(bptools.formatBB_MC_Question(len(parts) + 1,
		'<p>How many double-crossover offspring were observed?</p>',
		[count_choices[value] for value in sorted(count_choices)], count_choices[dco_count]))
	left_rate = fractions.Fraction(sum(left_counts), total)
	right_rate = fractions.Fraction(sum(right_counts), total)
	expected = total * left_rate * right_rate
	setup = testcross_chain_lib.setup_html(cross)
	interval_rates = None
	if short_exam:
		shorter, longer = sorted((left_rate, right_rate))
		interval_rates = (shorter, longer)
		setup += f'<p>The two shorter recombination frequencies are {float(shorter):.2%} and {float(longer):.2%}.</p>'
	parts.append(interference_question(len(parts) + 1, dco_count, expected,
		counts[doubles[0]], sum(left_counts) - dco_count, total, interval_rates=interval_rates))
	return bpq_chains.writer.QuestionChain(setup, parts)


#============================================
def main() -> None:
	"""Write the three-point testcross question chains."""
	parser = bpq_chains.writer.make_chain_parser(description=__doc__,
		short_exam_help='Generate the 8-question exam with two supplied frequencies (default: 11-question quiz).')
	args = parser.parse_args()
	bpq_chains.writer.collect_and_write_chains(lambda: make_chain(args.short_exam), args=args)


if __name__ == '__main__':
	main()
