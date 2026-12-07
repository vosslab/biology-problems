#!/usr/bin/env python3
"""Select the gametes or crossover products of an inversion heterozygote."""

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
LEAD_INS = {
	'gametes': 'Ignore any products of chromosome breakage after the crossover. '
		'Which chromatids can reach a gamete intact?',
	'recombinants': 'Which chromatids are produced directly by the crossover?',
}


@dataclasses.dataclass(frozen=True)
class Chromatid:
	markers: Markers
	junctions: tuple[int, ...] = ()


@dataclasses.dataclass(frozen=True)
class InversionCase:
	standard: Chromatid
	inverted: Chromatid
	recombinants: tuple[Chromatid, Chromatid]
	deletion: Chromatid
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
	# Error: excise the inversion interval and rejoin the flanks.
	deletion = Chromatid(standard[:start] + standard[stop:], (start,))
	return InversionCase(Chromatid(standard), Chromatid(inverted, (start, stop)),
		recombinants, deletion, (cut, inverted_cut))


def draw_chromatid(chromatid: Chromatid, *, crossover_gap: int | None = None) -> str:
	return visuallib.draw_inversion_chromatid(chromatid.markers, chromatid.junctions, crossover_gap=crossover_gap)


def write_question(number: int, args: argparse.Namespace) -> object:
	inversion, target = args.initial_cases.pop() if args.initial_cases else random.choice(args.cases)
	gene_count = 2 * FLANK_GENES + random.choice(INVERSION_SIZES)
	loci = string.ascii_uppercase[:gene_count]
	families = bptools.get_indices_for_color_wheel(2, len(HOMOLOG_COLORS))
	random.shuffle(families)
	standard_color = HOMOLOG_COLORS[families[0]][0]
	inverted_colors = HOMOLOG_COLORS[families[1]]
	inside_gaps = range(FLANK_GENES + 1, gene_count - FLANK_GENES)
	cut_gap, peri_gap = random.sample(inside_gaps, 2)
	para_gap = random.choice((FLANK_GENES // 2, gene_count - FLANK_GENES // 2))
	para = make_inversion(loci, cut_gap, para_gap, standard_color, inverted_colors)
	peri = make_inversion(loci, cut_gap, peri_gap, standard_color, inverted_colors)
	case = para if inversion == 'para' else peri
	parents = (case.standard, case.inverted)
	stem = visuallib.merge_tables([draw_chromatid(parent, crossover_gap=gap)
		for parent, gap in zip(parents, case.crossover_gaps)])
	stem += '<p>The lower homolog has an inversion between the white zigzags. '
	stem += f'The X marks show where the two chromatids cross over between {loci[cut_gap - 1]} and {loci[cut_gap]}.</p>'

	# Use the other inversion's products and the other stage as distractors.
	candidates = (case.standard, para.inverted, peri.inverted, *para.recombinants,
		*peri.recombinants, case.deletion)
	answers = case.recombinants if target == 'recombinants' else parents
	if target == 'gametes' and inversion == 'peri':
		answers += case.recombinants
	box_count = 'FOUR' if len(answers) == 4 else 'TWO'
	stem += f'<p>{LEAD_INS[target]} <strong>CHECK {box_count} BOXES below!</strong></p>'
	distractors = [candidate for candidate in candidates if candidate not in answers]
	selected = random.sample(distractors, args.num_choices - len(answers))
	choices = [draw_chromatid(candidate) for candidate in (*answers, *selected)]
	random.shuffle(choices)
	return bptools.formatBB_MA_Question(number, stem, choices,
		[draw_chromatid(answer) for answer in answers])


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	bptools.add_choice_args(parser, default=6)
	mode = parser.add_mutually_exclusive_group()
	mode.add_argument('-p', '--para-only', dest='inversion', action='store_const', const='para',
		help='Use paracentric prompts only.')
	mode.add_argument('-P', '--peri-only', dest='inversion', action='store_const', const='peri',
		help='Use pericentric prompts only.')
	parser.set_defaults(duplicates=None)
	args = parser.parse_args()
	min_choices = 3 if args.inversion == 'para' else 5
	if not min_choices <= args.num_choices <= MAX_CHOICES:
		parser.error(f'--num-choices must be between {min_choices} and {MAX_CHOICES} for this mode.')
	inversions = (args.inversion,) if args.inversion else ('para', 'peri')
	args.cases = [(inversion, target) for inversion in inversions for target in LEAD_INS]
	args.initial_cases = random.sample(args.cases, len(args.cases))
	if args.duplicates is None:
		args.duplicates = len(args.cases)
	return args


def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile(args.inversion)
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
