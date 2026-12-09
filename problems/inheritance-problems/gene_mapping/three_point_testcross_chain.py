#!/usr/bin/env python3
"""Generate linked interval questions from a three-point fruit fly testcross."""

# Standard Library
import random

# Local repo modules
import bptools
import bpq_chains.writer
import gene_map_class_lib
import testcross_chain_lib


def interval_question(
		number: int, cross: gene_map_class_lib.GeneMappingClass, pair: str, other_pair: str,
) -> bptools.item_types.MC:
	"""Make choices from the counts included by each crossover interpretation."""
	recombinants = set(cross.get_all_recombinants_for_gene_pair(tuple(pair)))
	other_recombinants = set(cross.get_all_recombinants_for_gene_pair(tuple(other_pair)))
	counts = cross.genotype_counts
	candidates = (
		recombinants,
		recombinants - other_recombinants,  # Counts only single crossovers in this interval.
		recombinants & other_recombinants,  # Counts only double crossovers.
		recombinants ^ other_recombinants,  # Uses recombination between the outer genes.
		cross.parental_genotypes_tuple,  # Counts the two parental classes.
	)
	choices_by_distance = {}
	for genotypes in candidates:
		values = [counts[genotype] for genotype in genotypes]
		distance = round(sum(values) / cross.progeny_count_int * 100, 2)
		choices_by_distance.setdefault(distance, cross.values_to_text(values))
	answer = next(iter(choices_by_distance.values()))
	choices = [choices_by_distance[distance] for distance in sorted(choices_by_distance)]
	first, second = sorted(pair.upper())
	stem = f'<p>What is the map distance between genes <i>{first}</i> and <i>{second}</i>?</p>'
	return bptools.formatBB_MC_Question(number, stem, choices, answer)


def make_chain() -> bpq_chains.writer.QuestionChain:
	"""Draw one cross for both adjacent-interval questions."""
	cross = testcross_chain_lib.draw_cross(3)
	order = cross.gene_order_str
	pairs = [order[:2], order[1:]]
	random.shuffle(pairs)
	parts = [
		interval_question(1, cross, pairs[0], pairs[1]),
		interval_question(2, cross, pairs[1], pairs[0]),
	]
	return bpq_chains.writer.QuestionChain(testcross_chain_lib.setup_html(cross), parts)


def main() -> None:
	"""Write one or more complete three-point chains."""
	bpq_chains.writer.collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
