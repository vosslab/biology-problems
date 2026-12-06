#!/usr/bin/env python3
"""Ask students to read a whole-chromosome gain or loss."""

import random
import argparse

import bptools
import cytogenetic_lib


def write_question(N: int, args: argparse.Namespace) -> bptools.item_types.MC:
	chromosome = random.choice(cytogenetic_lib.CHROMOSOMES)
	sign = random.choice(("+", "-"))
	count = 47 if sign == "+" else 45

	if chromosome in cytogenetic_lib.AUTOSOMES:
		complement = random.choice(cytogenetic_lib.SEX_COMPLEMENTS)
		notation = cytogenetic_lib.karyotype_text(count, complement, sign + chromosome)
		stem = f"{cytogenetic_lib.notation_html(notation)}<br />Which whole-chromosome change does this show?"
		answer = cytogenetic_lib.describe_event(sign + chromosome)
		other = random.choice([label for label in cytogenetic_lib.AUTOSOMES if label != chromosome])
		opposite = "-" if sign == "+" else "+"
		distractors = [
			# Reverse gain and loss.
			cytogenetic_lib.describe_event(opposite + chromosome),
			# Read the right change on the wrong chromosome.
			cytogenetic_lib.describe_event(sign + other),
			# Read the opposite change on the wrong chromosome.
			cytogenetic_lib.describe_event(opposite + other),
			# Confuse whole-chromosome aneuploidy with a structural change.
			f"a partial {'duplication' if sign == '+' else 'deletion'} of chromosome {chromosome}",
		]
	else:
		# Read the observed complement without inferring the origin of the gain or loss.
		observed = ("XX", "XXX", "XXY", "XYY", "X", "XY")
		if sign == "-":
			key = "X"
		else:
			key = random.choice(("XXX", "XXY", "XYY"))
		notation = cytogenetic_lib.karyotype_text(count, key)
		stem = f"{cytogenetic_lib.notation_html(notation)}<br />Which sex chromosomes are present?"
		answer = cytogenetic_lib.sex_chromosome_description(key)
		# Miscount the copies or mistake X for Y. XX and XY ignore the aneuploidy.
		distractors = [cytogenetic_lib.sex_chromosome_description(token) for token in observed if token != key]

	random.shuffle(distractors)
	choices = [answer, *distractors[:args.num_choices - 1]]
	random.shuffle(choices)
	return bptools.formatBB_MC_Question(N, stem, choices, answer)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description="Generate cytogenetic notation questions.")
	bptools.add_choice_args(parser, default=5)
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile(f"{args.num_choices}_choices")
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == "__main__":
	main()
