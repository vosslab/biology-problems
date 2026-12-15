#!/usr/bin/env python3
"""Classify unordered tetrads, estimate pairwise distances, and infer gene order."""

import itertools
import random
from collections import defaultdict

import bptools

from bpq_chains.writer import MatchingPart, QuestionChain, collect_and_write_chains, make_chain_parser

import genemaplib
import tetrad_chain_lib
import tetrad_solver_lib
import tetradlib


CLASS_CODES = ('PD', 'NPD', 'TT')
PD, NPD, TT = range(len(CLASS_CODES))


def draw_counts(genes: str, parent: str) -> dict:
	"""Draw a usable six-set table from the usual moderate interval range."""
	order = genemaplib.get_random_gene_order(genes)
	parental_tetrad = tetradlib.make_ditype_from_genotype_str(parent, genes)
	triplets = [sorted(values) for values in genemaplib.get_all_distance_triplets(msg=False)]
	pool = [values for values in triplets if values[1] <= 24 and len(set(values)) == 3]
	random.shuffle(pool)
	for distances in pool:
		total = genemaplib.get_general_progeny_size(distances) * 3
		counts = tetradlib.generate_progeny_counts(parent, order, distances, total, genes)
		if (tetradlib.check_if_progeny_counts_are_valid(counts)
				and tetrad_chain_lib.vary_parental_count(counts, parental_tetrad, distances)):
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
def gene_order_question(number: int, distances: dict[str, float], gene_colors: dict[str, str]) -> bptools.item_types.MC:
	"""Offer one full order per possible arrangement, accounting for reversal."""
	genes = sorted(gene_colors)
	labels = {gene: bptools.colorHTMLText(gene, gene_colors[gene]) for gene in genes}
	order = tetrad_solver_lib.get_gene_order_from_distances(distances).upper()
	orders = {''.join(letters): ' &ndash; '.join(f'<strong>{labels[gene]}</strong>' for gene in letters)
		for letters in itertools.permutations(genes) if letters[0] < letters[-1]}
	answer = orders[min(order, order[::-1])]
	stem = '<p>Which gene order fits the data?</p>'
	return bptools.formatBB_MC_Question(number, stem, list(orders.values()), answer)


#============================================
def make_chain(short_exam: bool = False) -> QuestionChain:
	"""Share one table across the matching and distance items for all three pairs."""
	genes = genemaplib.get_gene_letters(3)
	parent = random.choice(genemaplib.generate_genotypes(genes))
	tetrads = draw_counts(genes, parent)
	parental_tetrad = tetradlib.make_ditype_from_genotype_str(parent, genes)
	other_parent = genemaplib.invert_genotype(parent, genes)
	total = sum(tetrads.values())
	locus_pairs = list(itertools.combinations(range(len(genes)), 2))
	if short_exam:
		random.shuffle(locus_pairs)
	preclassified = {}
	prompts = [f'Set {number}' for number in range(1, len(tetrads) + 1)]
	parts = []
	distances = {}
	for index, loci in enumerate(locus_pairs):
		gene_pair = ''.join(genes[index].upper() for index in loci)
		pair = '&ndash;'.join(gene_pair)
		projected = tetrad_solver_lib.get_pair_genotypes_from_tetrad(parental_tetrad, loci)
		_, parental_phase = tetrad_solver_lib.classify_pair_tetrad(projected)
		counts_by_class = defaultdict(list)
		matches = []
		for tetrad, count in sorted(tetrads.items()):
			classification = classify_tetrad(tetrad, loci, parental_phase)
			matches.append(classification)
			counts_by_class[classification].append(count)

		if short_exam and index > 0:
			preclassified[gene_pair.lower()] = [CLASS_CODES[match] for match in matches]
		else:
			stem = f'<p>For <strong>{pair}</strong>, match each tetrad set to its class. Letters may repeat.</p>'
			parts.append(MatchingPart(stem, prompts, tetrad_chain_lib.CLASS_CHOICES, matches))
		stem = f'<p>Which calculation uses the correct tetrad counts for the <strong>{pair}</strong> map distance?</p>'
		tt_sets = counts_by_class[TT]
		npd_sets = counts_by_class[NPD]
		choices, answer = tetrad_chain_lib.distance_choices(tt_sets, npd_sets, counts_by_class[PD])
		parts.append(bptools.formatBB_MC_Question(len(parts) + 1, stem, choices, answer))
		distances[gene_pair] = tetrad_solver_lib.calculate_distance_from_counts(sum(tt_sets), sum(npd_sets), total)

	instructions = (
		'Use only the named gene pair when classifying each set. You can record classifications '
		'in the blank columns.'
	)
	if short_exam:
		instructions = 'Classify each set for the gene pair with the blank column.'
	_, dark_colors = bptools.light_and_dark_color_wheel(len(genes))
	gene_colors = dict(zip(genes.upper(), dark_colors, strict=True))
	setup = (
		f'<p>Two haploid yeast strains, <code>{parent}</code> and <code>{other_parent}</code>, '
		f'were crossed. A plus sign marks a wildtype allele. {instructions}</p>'
		+ tetrad_chain_lib.DISTANCE_FORMULA
		+ tetradlib.make_progeny_html_table(tetrads, total, dark_colors=dark_colors, asci_side_by_side=True,
			pair_classes=preclassified)
	)
	parts.append(gene_order_question(len(parts) + 1, distances, gene_colors))
	chain = QuestionChain(setup, parts)
	return chain


def main() -> None:
	"""Write the native chain bank."""
	parser = make_chain_parser(description=__doc__,
		short_exam_help='Generate the 10-question exam with two filled-in gene-pair columns '
		'(default: 22-question quiz).')
	args = parser.parse_args()
	collect_and_write_chains(lambda: make_chain(args.short_exam), args=args)


if __name__ == '__main__':
	main()
