#!/usr/bin/env python3
"""Select the gametes or crossover products of an inversion heterozygote."""

import argparse
import dataclasses
import random

import bptools
import chromosome_lib.visuallib as visuallib


Markers = tuple[tuple[str, str, int], ...]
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
	'gametes': '<p>Ignore any products of chromosome breakage after the crossover. '
		'Which arrangements can reach a gamete as an intact chromosome? '
		'<strong>Select all that apply.</strong></p>',
	'recombinants': '<p>Which arrangements form directly from the crossover? '
		'<strong>Choose two.</strong></p>',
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


def reverse_segment(segment: Markers) -> Markers:
	return tuple((marker, color, -direction) for marker, color, direction in reversed(segment))


def make_inversion(loci: str, cut_gap: int, centromere_gap: int,
		standard_color: str = '#80C0FF', inverted_colors: tuple[str, str] = ('#FFAE80', '#FFDFCC')) -> InversionCase:
	"""Trace reciprocal exchanges, counting gaps in standard locus order."""
	# Empty tokens carry a centromere through the same reversal and exchange as the loci.
	markers = (*loci[:centromere_gap], '', *loci[centromere_gap:])
	start = 2 + (centromere_gap < 2)
	stop = len(loci) - 2 + (centromere_gap < len(loci) - 2)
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
		recombinants, deletion)


def draw_chromatid(chromatid: Chromatid) -> str:
	return visuallib.draw_inversion_chromatid(chromatid.markers, chromatid.junctions)


def write_question(number: int, args: argparse.Namespace) -> object:
	inversion, target = args.initial_cases.pop() if args.initial_cases else random.choice(args.cases)
	loci = bptools.generate_gene_letters(random.choice((7, 8)), clear=True).upper()
	families = bptools.get_indices_for_color_wheel(2, len(HOMOLOG_COLORS))
	random.shuffle(families)
	standard_color = HOMOLOG_COLORS[families[0]][0]
	inverted_colors = HOMOLOG_COLORS[families[1]]
	inside_gaps = list(range(3, len(loci) - 2))
	cut_gap, peri_gap = random.sample(inside_gaps, 2)
	para_gap = random.choice((1, len(loci) - 1))
	para = make_inversion(loci, cut_gap, para_gap, standard_color, inverted_colors)
	peri = make_inversion(loci, cut_gap, peri_gap, standard_color, inverted_colors)
	case = para if inversion == 'para' else peri
	parents = (case.standard, case.inverted)
	stem = visuallib.merge_tables([draw_chromatid(parent) for parent in parents])
	stem += '<p>The lower homolog has an inversion between the white zigzags. '
	stem += f'A single crossover occurs between loci {loci[cut_gap - 1]} and {loci[cut_gap]} '
	stem += 'in two nonsister chromatids.</p>'
	stem += LEAD_INS[target]

	# Use the other inversion's products and the other stage as distractors.
	candidates = (case.standard, para.inverted, peri.inverted, *para.recombinants,
		*peri.recombinants, case.deletion)
	answers = case.recombinants if target == 'recombinants' else parents
	if target == 'gametes' and inversion == 'peri':
		answers += case.recombinants
	choices = [draw_chromatid(candidate) for candidate in candidates]
	random.shuffle(choices)
	return bptools.formatBB_MA_Question(number, stem, choices,
		[draw_chromatid(answer) for answer in answers])


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	mode = parser.add_mutually_exclusive_group()
	mode.add_argument('-p', '--para-only', dest='inversion', action='store_const', const='para',
		help='Use paracentric prompts only.')
	mode.add_argument('-P', '--peri-only', dest='inversion', action='store_const', const='peri',
		help='Use pericentric prompts only.')
	parser.set_defaults(duplicates=None)
	args = parser.parse_args()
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
