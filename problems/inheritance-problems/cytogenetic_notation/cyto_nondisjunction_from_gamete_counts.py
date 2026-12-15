#!/usr/bin/env python3
"""Infer where nondisjunction occurred from gamete chromosome counts."""

import argparse
import itertools
import random

import bptools
import cyto_notation_lib


def question_data(haploid: int, meiosis_i: bool) -> tuple[str, list[str], str]:
	middle_counts = (haploid - 1, haploid + 1) if meiosis_i else (haploid, haploid)
	low, first, second, high = [cyto_notation_lib.gamete_count_html(count, haploid)
		for count in (haploid - 1, *middle_counts, haploid + 1)]
	diploid = cyto_notation_lib.color_text(f"{2 * haploid} chromosomes", cyto_notation_lib.REFERENCE_COLOR)
	stem = (
		f"<p>During meiosis in a diploid cell with {diploid}, one nondisjunction event "
		f"produces gametes with {low}, {first}, {second}, and {high} chromosomes. "
		"What failed to separate?</p>"
	)
	choices = [
		"Homologous chromosomes in meiosis I",
		"Sister chromatids in meiosis II",
		# Identify the wrong structure for the named division.
		"Sister chromatids in meiosis I",
		"Homologous chromosomes in meiosis II",
	]
	answer = choices[0 if meiosis_i else 1]
	return stem, choices, answer


def write_question(number: int, args: argparse.Namespace) -> bptools.item_types.MC | None:
	if not args.scenarios:
		return None
	stem, choices, answer = question_data(*args.scenarios.pop())
	random.shuffle(choices)
	return bptools.formatBB_MC_Question(number, stem, choices, answer)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	args.scenarios = list(itertools.product(range(4, 41), (True, False)))
	random.shuffle(args.scenarios)
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == "__main__":
	main()
