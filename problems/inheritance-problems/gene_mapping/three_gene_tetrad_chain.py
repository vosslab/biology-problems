#!/usr/bin/env python3
"""Classify six unordered tetrad sets and estimate distances for three gene pairs."""

import itertools
import math
import random
from collections import Counter

import bptools

from bpq_chains.writer import MatchingPart, QuestionChain, collect_and_write_chains

import genemaplib
import tetrad_solver_lib
import tetradlib


CLASS_CHOICES = ('Parental ditype (PD)', 'Nonparental ditype (NPD)', 'Tetratype (TT)')
PD, NPD, TT = range(len(CLASS_CHOICES))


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


def distance_choices(tt_count: int, npd_count: int, total: int) -> tuple:
	"""Show worked calculations that distinguish common weighting errors."""
	weights = (
		(0.5, 3), # Perkins estimate.
		(0.5, 0), # Ignore NPD tetrads.
		(0.5, 1), # Count each NPD once.
		(1, 3),   # Count each TT in full.
		(0.5, 6), # Double the contribution from NPD tetrads.
	)
	options = {}
	for tt_weight, npd_weight in weights:
		tt_term = f'&frac12; &times; {tt_count:,}' if tt_weight == 0.5 else f'{tt_count:,}'
		numerator = f'{tt_term} + {npd_weight} &times; {npd_count:,}' if npd_weight else tt_term
		distance = 100 * (tt_weight * tt_count + npd_weight * npd_count) / total
		rounded = round(distance, 2)
		relation = '=' if math.isclose(distance, rounded) else '&asymp;'
		choice = f'({numerator}) &divide; {total:,} &times; 100 {relation} {rounded:g} cM'
		options.setdefault(rounded, choice)
	correct = round(tetrad_solver_lib.calculate_distance_from_counts(tt_count, npd_count, total), 2)
	wrong = [value for value in options if value != correct]
	selected = sorted(random.sample(wrong, min(3, len(wrong))) + [correct])
	choices = [options[value] for value in selected]
	answer = options[correct]
	return choices, answer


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
		'<p>Map distance (cM) = (&frac12; &times; TT + 3 &times; NPD) &divide; total tetrads '
		'&times; 100. TT and NPD are the numbers of tetrads in those classes.</p>'
		+ tetradlib.make_progeny_html_table(tetrads, total, show_asci=False)
	)
	prompts = [f'Set {number}' for number in range(1, len(tetrads) + 1)]
	parts = []
	for loci in itertools.combinations(range(len(genes)), 2):
		pair = '&ndash;'.join(genes[index].upper() for index in loci)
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
		parts.append(MatchingPart(stem, prompts, CLASS_CHOICES, matches))
		stem = f'<p>Which calculation gives the direct map distance for <strong>{pair}</strong>?</p>'
		choices, answer = distance_choices(counts[TT], counts[NPD], total)
		parts.append(bptools.formatBB_MC_Question(len(parts) + 1, stem, choices, answer))

	chain = QuestionChain(setup, parts)
	return chain


def main() -> None:
	"""Write the native chain bank."""
	collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
