#!/usr/bin/env python3
"""Identify homologous chromosomes from false-color Giemsa banding diagrams."""

import bptools
import chromosome_banding


BAND_STYLES = {
	'D': ('#1a52ff', 'blue'),
	'M': ('#ff80d4', 'magenta'),
	'G': ('#ffd080', 'orange'),
	'L': ('#80ffe5', 'teal'),
}


def write_question(number: int, _args) -> bptools.item_types.MC:
	introduction = ('The diagrams show Giemsa banding in false color. '
		'Each color represents a different staining intensity.')
	return chromosome_banding.make_banding_question(number, introduction, band_styles=BAND_STYLES)


def parse_arguments():
	return bptools.make_arg_parser(description=__doc__).parse_args()


def main() -> None:
	args = parse_arguments()
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == '__main__':
	main()
