#!/usr/bin/env python3
"""Classify unordered tetrads, estimate pairwise distances, and infer gene order."""

import itertools
import random
from collections import Counter

import bptools

from bpq_chains.writer import MatchingPart, QuestionChain, collect_and_write_chains

import genemaplib
import tetrad_chain_lib
import tetrad_solver_lib
import tetradlib


PD, NPD, TT = range(len(tetrad_chain_lib.CLASS_CHOICES))


def draw_counts(genes: str, parent: str) -> dict:
	"""Draw a usable six-set table from the usual moderate interval range."""
	order = genemaplib.get_random_gene_order(genes)
	triplets = [sorted(values) for values in genemaplib.get_all_distance_triplets(msg=False)]
	pool = [values for values in triplets if values[1] <= 24 and len(set(values)) == 3]
	random.shuffle(pool)
	for distances in pool:
		total = genemaplib.get_general_progeny_size(distances) * 3
		counts = tetradlib.generate_progeny_counts(parent, order, distances, total, genes)
		if tetradlib.check_if_progeny_counts_are_valid(counts):
			return counts
	raise ValueError('Could not draw a usable three-gene tetrad table')


def classify_tetrad(tetrad: tuple, loci: tuple, parental_phase: tuple) -> int:
	"""Return the index of the tetrad's matching choice for the two loci."""
	projected = tetrad_solver_lib.get_pair_genotypes_from_tetrad(tetrad, loci)
	tetrad_type, phase = tetrad_solver_lib.classify_pair_tetrad(projected)
	if tetrad_type == 'tetratype':
		return TT
	return PD if phase == parental_phase else NPD


#============================================
def gene_order_question(number: int, distances: dict[str, float]) -> bptools.item_types.MC:
	"""Key the middle gene from the three distances on the worksheet."""
	genes = sorted(set(''.join(distances)))
	order = tetrad_solver_lib.get_gene_order_from_distances(distances)
	stem = '<p>Based on the three map distances, which gene is in the middle?</p>'
	return bptools.formatBB_MC_Question(number, stem, genes, order[1].upper())


#============================================
def make_chain() -> QuestionChain:
	"""Share one table across the matching and distance items for all three pairs."""
	genes = genemaplib.get_gene_letters(3)
	parent = random.choice(genemaplib.generate_genotypes(genes))
	tetrads = draw_counts(genes, parent)
	parental_tetrad = tetradlib.make_ditype_from_genotype_str(parent, genes)
	other_parent = genemaplib.invert_genotype(parent, genes)
	total = sum(tetrads.values())
	setup = (
		f'<p>Two haploid yeast strains, <code>{parent}</code> and <code>{other_parent}</code>, '
		'were crossed. A plus sign marks a wildtype allele. Use only the named gene pair '
		'when classifying each set. You can record classifications in the blank columns.</p>'
		+ tetrad_chain_lib.DISTANCE_FORMULA
		+ tetradlib.make_progeny_html_table(tetrads, total, asci_side_by_side=True)
	)
	prompts = [f'Set {number}' for number in range(1, len(tetrads) + 1)]
	parts = []
	distances = {}
	for loci in itertools.combinations(range(len(genes)), 2):
		gene_pair = ''.join(genes[index].upper() for index in loci)
		pair = '&ndash;'.join(gene_pair)
		projected = tetrad_solver_lib.get_pair_genotypes_from_tetrad(parental_tetrad, loci)
		_, parental_phase = tetrad_solver_lib.classify_pair_tetrad(projected)
		counts = Counter()
		matches = []
		for tetrad, count in sorted(tetrads.items()):
			classification = classify_tetrad(tetrad, loci, parental_phase)
			matches.append(classification)
			counts[classification] += count

		stem = (
			f'<p>For <strong>{pair}</strong>, match each tetrad set to its class. '
			'Letters may repeat.</p>'
		)
		parts.append(MatchingPart(stem, prompts, tetrad_chain_lib.CLASS_CHOICES, matches))
		stem = f'<p>Which calculation gives the direct map distance for <strong>{pair}</strong>?</p>'
		choices, answer = tetrad_chain_lib.distance_choices(counts[TT], counts[NPD], total)
		parts.append(bptools.formatBB_MC_Question(len(parts) + 1, stem, choices, answer))
		distances[gene_pair] = tetrad_solver_lib.calculate_distance_from_counts(counts[TT], counts[NPD], total)

	parts.append(gene_order_question(len(parts) + 1, distances))
	chain = QuestionChain(setup, parts)
	return chain


def main() -> None:
	"""Write the native chain bank."""
	collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
