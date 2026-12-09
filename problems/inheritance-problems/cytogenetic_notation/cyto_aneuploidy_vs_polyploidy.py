#!/usr/bin/env python3
"""Distinguish aneuploidy from polyploidy using chromosome counts."""

import argparse
import itertools
import random

import bptools


def question_data(haploid: int, whole_sets: int, change: int) -> tuple[str, list[str], str]:
	diploid = 2 * haploid
	set_count = bptools.number_to_cardinal(whole_sets)
	imbalance = "one extra chromosome" if change > 0 else "one chromosome missing"
	aneuploid = f"the diploid set with {imbalance} ({diploid + change} total)"
	polyploid = f"{set_count} complete chromosome sets ({whole_sets * haploid} total)"
	cells = [aneuploid, polyploid]
	random.shuffle(cells)
	stem = (
		f"<p>A diploid species has {diploid} chromosomes. "
		f"Cell I has {cells[0]}. Cell II has {cells[1]}. Which cells are aneuploid?</p>"
	)
	# The distractors swap the cells, classify both alike, or classify neither as aneuploid.
	choices = ["Cell I only", "Cell II only", "Both cells", "Neither cell"]
	answer = choices[cells.index(aneuploid)]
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
	args.scenarios = list(itertools.product(range(4, 21), (3, 4), (-1, 1)))
	random.shuffle(args.scenarios)
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == "__main__":
	main()
