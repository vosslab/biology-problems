#!/usr/bin/env python3
"""Identify homologous chromosomes by their multicolor FISH banding patterns."""

import random

import bptools
import chromosome_banding


BAND_STYLES = {
	'B': ('#1a52ff', 'blue'),
	'M': ('#ff80d4', 'magenta'),
	'O': ('#ffd080', 'orange'),
	'T': ('#80ffe5', 'teal'),
}


def write_question(number: int, _args) -> bptools.item_types.MC:
	short_arm = ''.join(random.sample('BBMMOOT', 7))
	long_arm = ''.join(random.sample('BBBBMMMMOOOTTTT', 15))
	introduction = ('Multicolor fluorescence in situ hybridization (FISH) banding uses fluorescent '
		'probes to show different chromosome regions in different colors.')
	return chromosome_banding.format_homolog_question(number, short_arm, long_arm, introduction,
		'reference chromosome', band_styles=BAND_STYLES)


def parse_arguments():
	return bptools.make_arg_parser(description=__doc__).parse_args()


def main() -> None:
	args = parse_arguments()
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == '__main__':
	main()
