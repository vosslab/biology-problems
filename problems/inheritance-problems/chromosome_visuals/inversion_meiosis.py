#!/usr/bin/env python3
"""Select the two direct crossover products of an inversion heterozygote."""

import argparse
import dataclasses
import random
import string

import bptools
import chromosome_lib.visuallib as visuallib


Markers = tuple[tuple[str, str, int], ...]
FLANK_GENES = 4
INVERSION_SIZES = (4, 5)
MAX_CHOICES = 8
# Light and Extra light pairs in the hue order of docs/COLOR_PALETTE.md.
HOMOLOG_COLORS = (
	('#FF8080', '#FFCCCC'),  # Red
	('#FFAE80', '#FFDFCC'),  # Dark orange
	('#FFD080', '#FFECCC'),  # Light orange
	('#FFFF80', '#FFFFCC'),  # Dark yellow
	('#BFFF80', '#E6FFCC'),  # Lime green
	('#80FF80', '#CCFFCC'),  # Green
	('#80FFE5', '#CCFFF5'),  # Teal
	('#80FEFF', '#CCFFFF'),  # Cyan
	('#84CDFA', '#CEEBFD'),  # Sky blue
	('#809FFF', '#CCD9FF'),  # Blue
	('#80C0FF', '#CCE6FF'),  # Navy
	('#D78DF2', '#EFD1FA'),  # Purple
	('#FF80D4', '#FFCCEE'),  # Magenta
	('#FF80BF', '#FFCCE6'),  # Pink
)


@dataclasses.dataclass(frozen=True)
class Chromatid:
	markers: Markers
	junctions: tuple[int, ...] = ()


@dataclasses.dataclass(frozen=True)
class InversionCase:
	standard: Chromatid
	inverted: Chromatid
	recombinants: tuple[Chromatid, Chromatid]
	crossover_gaps: tuple[int, int]


def reverse_segment(segment: Markers) -> Markers:
	return tuple((marker, color, -direction) for marker, color, direction in reversed(segment))


def make_inversion(loci: str, cut_gap: int, centromere_gap: int,
		standard_color: str = '#80C0FF', inverted_colors: tuple[str, str] = ('#FFAE80', '#FFDFCC')) -> InversionCase:
	"""Trace reciprocal exchanges, counting gaps in standard locus order."""
	# Empty tokens carry a centromere through the same reversal and exchange as the loci.
	markers = (*loci[:centromere_gap], '', *loci[centromere_gap:])
	end_gap = len(loci) - FLANK_GENES
	start = FLANK_GENES + (centromere_gap < FLANK_GENES)
	stop = end_gap + (centromere_gap < end_gap)
	cut = cut_gap + (centromere_gap < cut_gap)
	inverted_cut = start + stop - cut
	standard = tuple((marker, standard_color, 1) for marker in markers)
	inverted_color, interval_color = inverted_colors
	other = tuple((marker, interval_color if start <= index < stop else inverted_color, 1)
		for index, marker in enumerate(markers))
	inverted = other[:start] + reverse_segment(other[start:stop]) + other[stop:]
	# Each product retains one inversion junction in addition to the new crossover join.
	right_length = len(standard) - cut
	recombinants = (
		Chromatid(standard[:cut] + reverse_segment(inverted[:inverted_cut]),
			(cut, cut + inverted_cut - start)),
		Chromatid(reverse_segment(standard[cut:]) + inverted[inverted_cut:],
			(right_length, right_length + stop - inverted_cut)),
	)
	return InversionCase(Chromatid(standard), Chromatid(inverted, (start, stop)),
		recombinants, (cut, inverted_cut))


def crossover_distractors(case: InversionCase, nearby: InversionCase) -> list[Chromatid]:
	standard, inverted = case.standard.markers, case.inverted.markers
	start, stop = case.inverted.junctions
	cut, inverted_cut = case.crossover_gaps
	# Error: swap the displayed right pieces without reorienting the inverted chromatid.
	wrong_joins = (
		Chromatid(standard[:cut] + inverted[inverted_cut:], (cut, cut + stop - inverted_cut)),
		Chromatid(inverted[:inverted_cut] + standard[cut:], (start, inverted_cut)),
	)
	# Error: trace the lower chromatid as if its pale segment had never been inverted.
	unreversed = inverted[:start] + reverse_segment(inverted[start:stop]) + inverted[stop:]
	wrong_order = (
		Chromatid(standard[:cut] + unreversed[cut:], (cut, stop)),
		Chromatid(unreversed[:cut] + standard[cut:], (start, cut)),
	)
	# The nearby products model a correctly traced exchange at the wrong locus gap.
	first_choices = []
	extra_choices = []
	for pair in (wrong_joins, wrong_order, nearby.recombinants):
		first, extra = random.sample(pair, 2)
		first_choices.append(first)
		extra_choices.append(extra)
	random.shuffle(first_choices)
	random.shuffle(extra_choices)
	return first_choices + extra_choices


def draw_chromatid(chromatid: Chromatid) -> str:
	return visuallib.draw_inversion_chromatid(chromatid.markers, chromatid.junctions)


def write_question(number: int, args: argparse.Namespace) -> object:
	inversion = args.initial_cases.pop() if args.initial_cases else random.choice(args.inversions)
	gene_count = 2 * FLANK_GENES + random.choice(INVERSION_SIZES)
	loci = string.ascii_uppercase[:gene_count]
	families = bptools.get_indices_for_color_wheel(2, len(HOMOLOG_COLORS))
	random.shuffle(families)
	standard_color = HOMOLOG_COLORS[families[0]][0]
	inverted_colors = HOMOLOG_COLORS[families[1]]
	inside_gaps = range(FLANK_GENES + 1, gene_count - FLANK_GENES)
	if inversion == 'para':
		centromere_gap = random.choice((FLANK_GENES // 2, gene_count - FLANK_GENES // 2))
	else:
		centromere_gap = random.choice(inside_gaps)
	crossover_sites = [gap for gap in inside_gaps if gap != centromere_gap]
	cut_gap, nearby_gap = random.sample(crossover_sites, 2)
	case = make_inversion(loci, cut_gap, centromere_gap, standard_color, inverted_colors)
	nearby = make_inversion(loci, nearby_gap, centromere_gap, standard_color, inverted_colors)
	cut, inverted_cut = case.crossover_gaps
	inverted_length = len(case.inverted.markers)
	# Mirror the lower chromatid's gaps along with its markers in the setup diagram.
	lower_junctions = tuple(inverted_length - gap for gap in reversed(case.inverted.junctions))
	stem = visuallib.draw_inversion_pair(case.standard.markers, reverse_segment(case.inverted.markers),
		lower_junctions, (cut, inverted_length - inverted_cut))
	stem += '<p>The white zigzags mark the ends of the inversion. '
	stem += 'The lower chromatid is shown end-for-end to align the genes in the inverted region. '
	stem += f'The X marks the crossover between loci {loci[cut_gap - 1]} and {loci[cut_gap]}.</p>'
	choice_count = bptools.number_to_cardinal(args.num_choices)
	stem += f'<p>Among the {choice_count} choices below, which two (2) chromatids form directly from the crossover?</p>'
	stem += '<p><strong>CHECK TWO BOXES below!</strong></p>'

	answers = [draw_chromatid(product) for product in case.recombinants]
	distractors = crossover_distractors(case, nearby)
	choices = answers + [draw_chromatid(candidate) for candidate in distractors[:args.num_choices - len(answers)]]
	random.shuffle(choices)
	return bptools.formatBB_MA_Question(number, stem, choices, answers)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	bptools.add_choice_args(parser, default=5)
	mode = parser.add_mutually_exclusive_group()
	mode.add_argument('-p', '--para-only', dest='inversion', action='store_const', const='para',
		help='Use paracentric prompts only.')
	mode.add_argument('-P', '--peri-only', dest='inversion', action='store_const', const='peri',
		help='Use pericentric prompts only.')
	parser.set_defaults(duplicates=None)
	args = parser.parse_args()
	if not 3 <= args.num_choices <= MAX_CHOICES:
		parser.error(f'--num-choices must be between 3 and {MAX_CHOICES}.')
	args.inversions = (args.inversion,) if args.inversion else ('para', 'peri')
	args.initial_cases = random.sample(args.inversions, len(args.inversions))
	if args.duplicates is None:
		args.duplicates = len(args.inversions)
	return args


def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile(args.inversion)
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
