#!/usr/bin/env python3
"""Predict zygote chromosome counts after fusion with an aneuploid gamete."""

import argparse
import itertools
import random

import bptools


def fusion_choice(first: int, second: int, outcome: str) -> str:
	return f"{first} + {second} = {first + second} chromosomes ({outcome})"


def question_data(haploid: int, change: int) -> tuple[str, list[str], str]:
	abnormal = haploid + change
	outcome, opposite = ("trisomy", "monosomy") if change > 0 else ("monosomy", "trisomy")
	stem = (
		f"<p>A normal gamete has {haploid} chromosomes. A gamete from the same species with {abnormal} "
		"chromosomes following a single nondisjunction event fuses with the normal gamete. "
		"What is the chromosome count and condition of the resulting zygote?</p>"
	)
	answer = fusion_choice(abnormal, haploid, outcome)
	choices = [
		answer,
		# Ignore the abnormal gamete's chromosome count.
		fusion_choice(haploid, haploid, "normal diploid"),
		# Use the reciprocal abnormal gamete's chromosome count.
		fusion_choice(haploid - change, haploid, opposite),
		# Use the correct count but reverse the condition.
		fusion_choice(abnormal, haploid, opposite),
	]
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
	args.scenarios = list(itertools.product(range(4, 41), (-1, 1)))
	random.shuffle(args.scenarios)
	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile())


if __name__ == "__main__":
	main()
