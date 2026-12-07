#!/usr/bin/env python3
"""Select the two direct products of unequal crossing over in a tandem repeat."""

import argparse
import itertools
import random
import string

import bptools
import chromosome_lib.visuallib as visuallib


Markers = tuple[tuple[str, str, int], ...]
MAX_PRODUCT_LOCI = 36


def shuffled_scenarios() -> list[tuple[int, int, int, int, int, int]]:
	scenarios = [
		(block_size, copies, left_size, right_size, upper_cut, lower_cut)
		for block_size, copies, left_size, right_size in itertools.product(
			range(2, 5), range(3, 7), range(2, 6), range(2, 6))
		for upper_cut, lower_cut in itertools.permutations(range(1, copies), 2)
		# Budget for the longest distractor, which can gain two extra copies.
		if (copies + abs(upper_cut - lower_cut) + 2) * block_size
		<= MAX_PRODUCT_LOCI - left_size - right_size
	]
	random.shuffle(scenarios)
	return scenarios


def reciprocal_products(upper: Markers, lower: Markers,
		upper_gap: int, lower_gap: int) -> tuple[Markers, Markers]:
	return upper[:upper_gap] + lower[lower_gap:], lower[:lower_gap] + upper[upper_gap:]


def repeat_boundaries(markers: Markers, block_size: int, left: int, right: int) -> tuple[int, ...]:
	return tuple(range(left, len(markers) - right + 1, block_size))


def draw_product(product: Markers, block: str, left: int, right: int) -> str:
	boundaries = repeat_boundaries(product, len(block), left, right)
	copies = len(boundaries) - 1
	unit = 'copy' if copies == 1 else 'copies'
	diagram = visuallib.draw_inversion_chromatid(product, boundaries)
	return f'<div>{diagram}<div>{copies} {unit} of {block}</div></div>'


def write_question(number: int, args: argparse.Namespace) -> bptools.item_types.MA:
	if not args.scenarios:
		args.scenarios = shuffled_scenarios()
	block_size, copies, left_size, right_size, upper_cut, lower_cut = args.scenarios.pop()
	locus_count = left_size + block_size + right_size
	first_locus = random.randrange(len(string.ascii_uppercase) - locus_count + 1)
	loci = string.ascii_uppercase[first_locus:first_locus + locus_count]
	centromere = random.randrange(1, left_size)
	left_flank = (*loci[:centromere], '', *loci[centromere:left_size])
	block = loci[left_size:left_size + block_size]
	right_flank = loci[left_size + block_size:]
	flank_lengths = (len(left_flank), len(right_flank))
	families = bptools.get_indices_for_color_wheel(2, len(visuallib.HOMOLOG_COLORS))
	random.shuffle(families)
	upper_colors, lower_colors = [visuallib.HOMOLOG_COLORS[index] for index in families]
	upper = (tuple((marker, upper_colors[0], 0) for marker in left_flank)
		+ tuple((marker, upper_colors[1], 0) for marker in block * copies)
		+ tuple((marker, upper_colors[0], 0) for marker in right_flank))
	lower = (tuple((marker.lower(), lower_colors[0], 0) for marker in left_flank)
		+ tuple((marker.lower(), lower_colors[1], 0) for marker in block * copies)
		+ tuple((marker.lower(), lower_colors[0], 0) for marker in right_flank))
	boundaries = repeat_boundaries(upper, block_size, *flank_lengths)
	crossover = boundaries[upper_cut], boundaries[lower_cut]
	products = reciprocal_products(upper, lower, *crossover)

	# Miscount the offset by tracing a nearby repeat boundary.
	offset = abs(upper_cut - lower_cut)
	wrong_products = []
	for wrong_offset in (offset - 1, offset + 1, offset + 2):
		if wrong_offset == 0:
			continue
		wrong_gaps = (boundaries[0], boundaries[wrong_offset])
		if upper_cut > lower_cut:
			wrong_gaps = wrong_gaps[::-1]
		wrong_products.extend(reciprocal_products(upper, lower, *wrong_gaps))
	# Treat the repeat copies as aligned.
	aligned = reciprocal_products(upper, lower, boundaries[upper_cut], boundaries[upper_cut])
	wrong_products.append(random.choice(aligned))

	stem = visuallib.draw_inversion_pair(upper, lower, boundaries, crossover, upper_breakpoints=boundaries)
	stem += ('<p>Uppercase and lowercase letters distinguish the two original chromatids. '
		f'The zigzags mark the boundaries of each copy of {block}. The X marks the crossover.</p>'
		'<p>Which two chromatids form directly from the marked crossover? Choose two answers.</p>')
	distractors = random.sample(wrong_products, 3)
	# The flanks and repeat block have fixed lengths within this question.
	ordered_products = sorted((*products, *distractors), key=len)
	answers = [draw_product(product, block, *flank_lengths) for product in products]
	choices = [draw_product(product, block, *flank_lengths) for product in ordered_products]
	return bptools.formatBB_MA_Question(number, stem, choices, answers)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	parser.set_defaults(scenarios=[])
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == '__main__':
	main()
