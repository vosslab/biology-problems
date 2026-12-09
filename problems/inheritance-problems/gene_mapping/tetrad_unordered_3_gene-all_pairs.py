#!/usr/bin/env python3
"""Classify unordered tetrads and estimate map distance for all three gene pairs."""

import random

import bptools
import genemaplib
import tetrad_solver_lib
import tetradlib


CLASS_LABELS = {'PD': 'Parental ditype (PD)', 'NPD': 'Nonparental ditype (NPD)',
	'TT': 'Tetratype (TT)'}


#============================================
def draw_counts(genes: str) -> dict:
	"""Use the same moderate interval range as the three-gene tetrad quiz."""
	order = genemaplib.get_random_gene_order(genes)
	pool = [sorted(values) for values in genemaplib.get_all_distance_triplets(msg=False)
		if len(set(values)) == 3 and sorted(values)[1] <= 24]
	for _ in range(100):
		distances = random.choice(pool)
		total = genemaplib.get_general_progeny_size(distances) * 3
		counts = tetradlib.construct_progeny_counts(genes, order, distances, total)
		if tetradlib.check_if_progeny_counts_are_valid(counts):
			return dict(sorted(counts.items()))
	raise ValueError('Could not draw a usable three-gene tetrad table')


#============================================
def classify_sets(counts: dict, indices: tuple, phase: tuple) -> list:
	"""Classify each table row using only the named two loci."""
	classes = []
	for row in counts:
		projected = tetrad_solver_lib.get_pair_genotypes_from_tetrad(row, indices)
		kind, alleles = tetrad_solver_lib.classify_pair_tetrad(projected)
		if kind == 'tetratype':
			classes.append('TT')
		else:
			classes.append('PD' if alleles == phase else 'NPD')
	return classes


#============================================
def distance_choices(tt: int, npd: int, total: int) -> tuple:
	"""Show evaluated calculations with typical TT and NPD weighting errors."""
	# Correct, leave out NPD, count NPD once, skip halving TT, or double NPD.
	methods = [(0.5, 3), (0.5, 0), (0.5, 1), (1, 3), (0.5, 6)]
	options = {}
	for tt_weight, npd_weight in methods:
		tt_term = f'&frac12; &times; {tt:,}' if tt_weight == 0.5 else f'{tt:,}'
		numerator = f'{tt_term} + {npd_weight} &times; {npd:,}' if npd_weight else tt_term
		value = 100 * (tt_weight * tt + npd_weight * npd) / total
		rounded = round(value, 2)
		relation = '=' if abs(value - rounded) < 1e-9 else '&asymp;'
		text = f'({numerator}) &divide; {total:,} &times; 100 {relation} {rounded:g} cM'
		options.setdefault(rounded, text)
	correct = round(tetrad_solver_lib.calculate_distance_from_counts(tt, npd, total), 2)
	wrong = [value for value in options if value != correct]
	selected = random.sample(wrong, min(3, len(wrong))) + [correct]
	return [options[value] for value in sorted(selected)], options[correct]


#============================================
def matching_record(stem: str, prompts: list, matches: list) -> str:
	"""Write the BBQ pairs for a print bank whose letters can repeat."""
	# The QTI MATCH validator requires a distinct choice for each prompt.
	pairs = [field for prompt, match in zip(prompts, matches, strict=True)
		for field in (prompt, CLASS_LABELS[match])]
	code = bptools.getCrc16_FromString(stem)
	key_code = bptools.getCrc16_FromString('|'.join(pairs))
	return '\t'.join(['MAT', f'<p>{code}_{key_code}</p> {stem}', *pairs]) + '\n'


#============================================
def make_questions(genes: str, counts: dict) -> list:
	"""Pair each classification bank with the distance based on the same rows."""
	total = sum(counts.values())
	parental_row = max(counts, key=counts.get)
	parents = ' and '.join(f'<code>{spore}</code>' for spore in sorted(set(parental_row)))
	_, _, details = tetrad_solver_lib.solve_unordered_tetrad_three_gene(counts, genes)
	setup = (
		'<p>Two haploid yeast strains were crossed. Their genotypes were '
		f'{parents}. A plus sign marks a wild-type allele. Use only the two named '
		'loci when classifying each set. You may write the class in the corresponding '
		'blank column before marking your answers.</p>'
		'<p>Map distance (cM) = (&frac12; &times; TT + 3 &times; NPD) &divide; total tetrads '
		'&times; 100. TT and NPD are the numbers of tetrads in those classes.</p>'
		+ tetradlib.make_progeny_html_table(counts, total, show_asci=False))
	prompts = [f'Set {number}' for number in range(1, len(counts) + 1)]
	questions = []
	for pair, tallies in details.items():
		number = len(questions) + 1
		label = '&ndash;'.join(pair)
		indices = tuple(genes.upper().index(gene) for gene in pair)
		projected = tetrad_solver_lib.get_pair_genotypes_from_tetrad(parental_row, indices)
		_, phase = tetrad_solver_lib.classify_pair_tetrad(projected)
		matches = classify_sets(counts, indices, phase)
		stem = f'<p>Match each tetrad set to its class for <strong>{label}</strong>. Letters may repeat.</p>'
		if not questions:
			stem = setup + stem
		questions.append(matching_record(stem, prompts, matches))
		stem = f'<p>Which calculation gives the direct tetrad map estimate for <strong>{label}</strong>?</p>'
		choices, answer = distance_choices(tallies['tt'], tallies['npd'], total)
		questions.append(bptools.formatBB_MC_Question(number + 1, stem, choices, answer))
	return questions


#============================================
def main() -> None:
	parser = bptools.make_arg_parser(description=__doc__)
	parser.set_defaults(duplicates=6)
	args = parser.parse_args()
	if args.bbexport or args.selftest or args.open_selftest:
		parser.error('Use the BBQ output with the print exam importer for reusable matching letters.')
	genes = genemaplib.get_gene_letters(3)
	items = make_questions(genes, draw_counts(genes))

	def write_question(number: int, _args: object) -> object | None:
		return items[number - 1] if number <= len(items) else None

	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile('MC-MAT'))


if __name__ == '__main__':
	main()
