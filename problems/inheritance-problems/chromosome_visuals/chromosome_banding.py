#!/usr/bin/env python3
"""Identify homologous chromosomes by their Giemsa staining patterns."""

import random

import bptools
import chromosome_lib.visuallib as visuallib


def format_homolog_question(number: int, short_arm: str, long_arm: str, introduction: str,
		reference_name: str, *, band_styles: dict[str, tuple[str, str]] | None = None
		) -> bptools.item_types.MC:
	"""Ask students to match both arms of an end-for-end reference chromosome."""
	short_shift = short_arm[1:] + short_arm[0]
	long_shift = long_arm[1:] + long_arm[0]
	patterns = [
		(short_arm, long_arm),
		# Compare only the long arm and miss the shift on the short arm.
		(short_shift, long_arm),
		# Compare only the short arm and miss the shift on the long arm.
		(short_arm, long_shift),
		# Compare chromosome shape alone and miss shifts on both arms.
		(short_shift, long_shift),
	]
	choices = [visuallib.draw_banded_chromosome(left, right, band_styles) for left, right in patterns]
	answer = choices[0]
	random.shuffle(choices)
	stem = f'<p>{introduction}</p>'
	stem += visuallib.draw_banded_chromosome(long_arm[::-1], short_arm[::-1], band_styles)
	stem += f'<p>Which one of the chromosomes below is homologous to the {reference_name} above?</p>'
	return bptools.formatBB_MC_Question(number, stem, choices, answer)


def write_question(number: int, _args) -> bptools.item_types.MC:
	short_arm = ''.join(random.sample('DDMMGLL', 7))
	long_arm = ''.join(random.sample('DDDDMMMGGGLLLLL', 15))
	introduction = ('Giemsa staining uses a dye to reveal a characteristic pattern of bands that '
		'vary in intensity along each chromosome.')
	return format_homolog_question(number, short_arm, long_arm, introduction, 'Giemsa-stained chromosome')


def parse_arguments():
	return bptools.make_arg_parser(description=__doc__).parse_args()


def main() -> None:
	args = parse_arguments()
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == '__main__':
	main()
