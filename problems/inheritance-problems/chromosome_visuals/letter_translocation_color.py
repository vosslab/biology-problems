#!/usr/bin/env python3
"""Identify an impossible colored-letter reciprocal translocation product."""

import argparse

import bptools
import chromosome_lib.lettertranslib as lettertranslib


TELOMERE_SYMBOLS = ('&#x25C0;', '&#x25B6;')


def color_html(text: str, rgb_color: str) -> str:
	markup = f'<span style="color: {rgb_color}; ">'
	markup += text
	markup += '</span>'
	return markup


def format_fragment(fragment: lettertranslib.Fragment, telomere_first: bool,
		show_telomere: bool = False) -> str:
	"""Render one oriented colored fragment for the text-only question."""
	markup = '<span style="font-family: monospace; font-size: 1.2em; '
	markup += 'display: inline-block; margin-left: 1px; margin-right: 1px;">'
	if show_telomere and telomere_first:
		markup += TELOMERE_SYMBOLS[0]
	markup += color_html(fragment.oriented_sequence(telomere_first), fragment.rgb_color)
	if show_telomere and not telomere_first:
		markup += TELOMERE_SYMBOLS[1]
	markup += '</span>'
	return markup


def format_chromosome(chromosome: lettertranslib.Chromosome,
		*, source: bool = False) -> str:
	"""Mark telomeres on the originals and the exchange point on the choices."""
	(first_fragment, first_telomere), (second_fragment, second_telomere) = chromosome.oriented_fragments()
	markup = format_fragment(first_fragment, first_telomere, source)
	if not source:
		markup += '<strong>&#x2261;</strong>'
	markup += format_fragment(second_fragment, second_telomere, source)
	return markup


def format_break(chromosome: lettertranslib.Chromosome) -> str:
	"""Render the two colored genes flanking an original break."""
	first, second = chromosome.break_genes()
	markup = '<span style="font-family: monospace; font-size: 1.2em; '
	markup += 'display: inline-block; margin-left: 1px; margin-right: 1px;">'
	markup += color_html(first, chromosome.fragment1.rgb_color)
	markup += '<strong>&#x23D0;</strong>'
	markup += color_html(second, chromosome.fragment2.rgb_color)
	markup += '</span>'
	return markup


def get_question_text(chromosome1: lettertranslib.Chromosome,
		chromosome2: lettertranslib.Chromosome) -> str:
	"""Present the two source chromosomes and their breaks."""
	question = '<p>In a reciprocal translocation, two nonhomologous chromosomes each break '
	question += 'once and exchange their terminal fragments. Gene order within each fragment '
	question += 'is preserved and only the junctions change.</p>'
	question += '<p>Two chromosomes with the gene sequences '
	question += format_chromosome(chromosome1, source=True)
	question += ' and ' + format_chromosome(chromosome2, source=True)
	question += ' undergo a reciprocal translocation after breaks between '
	question += format_break(chromosome1)
	question += ' and ' + format_break(chromosome2)
	question += ', where the triangles represent the telomeres.</p>'
	question += '<p>Which one of the following is <strong>NOT</strong> a possible product '
	question += 'of this translocation?</p>'
	return question


def write_question(number: int, args: argparse.Namespace) -> object:
	chromosome1, chromosome2 = lettertranslib.make_chromosomes(
		args.min_chromosome_size, args.min_fragment_size)
	candidates, answer = lettertranslib.make_choices(chromosome1, chromosome2, args.num_choices)
	choices = [format_chromosome(candidate) for candidate in candidates]
	answer_text = choices[candidates.index(answer)]
	question = bptools.formatBB_MC_Question(
		number, get_question_text(chromosome1, chromosome2), choices, answer_text)
	return question


def main() -> None:
	args = lettertranslib.parse_arguments()
	outfile = bptools.make_outfile()
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
