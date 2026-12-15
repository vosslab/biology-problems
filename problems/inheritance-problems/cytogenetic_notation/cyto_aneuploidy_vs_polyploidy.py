#!/usr/bin/env python3
"""Distinguish aneuploidy from polyploidy using chromosome counts."""

import argparse
import itertools
import random

import bptools
import cyto_notation_lib


def question_data(haploid: int, whole_sets: int, change: int) -> tuple[str, list[str], str]:
	diploid = 2 * haploid
	set_count = bptools.number_to_cardinal(whole_sets)
	imbalance = "one extra chromosome" if change > 0 else "one chromosome missing"
	aneuploid = f"the diploid set with {imbalance} ({diploid + change} total)"
	polyploid = f"{set_count} complete chromosome sets ({whole_sets * haploid} total)"
	cells = [aneuploid, polyploid]
	random.shuffle(cells)
	reference_count = cyto_notation_lib.color_text(f"{diploid} chromosomes", cyto_notation_lib.REFERENCE_COLOR)
	cell_one = cyto_notation_lib.color_text("Cell I", cyto_notation_lib.SAMPLE_COUNT_COLOR)
	cell_two = cyto_notation_lib.color_text("Cell II", cyto_notation_lib.SUBBAND_COLOR)
	stem = (
		f"<p>A diploid species has {reference_count}. "
		f"{cell_one} has {cells[0]}. {cell_two} has {cells[1]}. Which cells are aneuploid?</p>"
	)
	# The distractors swap the cells, classify both alike, or classify neither as aneuploid.
	choices = [f"{cell_one} only", f"{cell_two} only", "Both cells", "Neither cell"]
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
