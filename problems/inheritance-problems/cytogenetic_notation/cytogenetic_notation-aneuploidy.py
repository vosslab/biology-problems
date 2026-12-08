#!/usr/bin/env python3
"""Ask students to read a whole-chromosome gain or loss."""

import random
import argparse

import bptools
import cytogenetic_lib


COMMON_AUTOSOMAL_TRISOMIES = ("13", "18", "21")


def autosomal_trisomy_data() -> tuple[str, list[str], str]:
	chromosome, other_chromosome = random.sample(COMMON_AUTOSOMAL_TRISOMIES, 2)
	complement, other_complement = random.sample(cytogenetic_lib.SEX_COMPLEMENTS, 2)
	gain = "+" + chromosome
	description = cytogenetic_lib.describe_karyotype([(47, complement, (gain,), None)])
	stem = f"<p>A karyotype shows {description}. Which notation represents this karyotype?</p>"
	answer = cytogenetic_lib.karyotype_text(47, complement, gain)
	distractors = [
		# Read the right gain on a different chromosome.
		cytogenetic_lib.karyotype_text(47, complement, "+" + other_chromosome),
		# Misread the sex chromosome complement.
		cytogenetic_lib.karyotype_text(47, other_complement, gain),
		# Interpret an extra copy as a missing copy.
		cytogenetic_lib.karyotype_text(45, complement, "-" + chromosome),
		# Count the usual 46 chromosomes despite the extra copy.
		cytogenetic_lib.karyotype_text(46, complement, gain),
	]
	notations = [cytogenetic_lib.notation_html(notation) for notation in distractors]
	return stem, notations, cytogenetic_lib.notation_html(answer)


def whole_chromosome_change_data(chromosome: str, sign: str) -> tuple[str, list[str], str]:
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
	return stem, distractors, answer


def write_question(N: int, args: argparse.Namespace) -> bptools.item_types.MC:
	if args.scenario == "autosomal-trisomy":
		stem, distractors, answer = autosomal_trisomy_data()
	elif args.scenario == "sex-trisomy":
		stem, distractors, answer = whole_chromosome_change_data("X", "+")
	else:
		chromosome = random.choice(cytogenetic_lib.CHROMOSOMES)
		sign = random.choice(("+", "-"))
		stem, distractors, answer = whole_chromosome_change_data(chromosome, sign)
	random.shuffle(distractors)
	choices = [answer, *distractors[:args.num_choices - 1]]
	random.shuffle(choices)
	return bptools.formatBB_MC_Question(N, stem, choices, answer)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description="Generate cytogenetic notation questions.")
	bptools.add_choice_args(parser, default=5)
	parser.add_argument("-s", "--scenario", choices=("mixed", "sex-trisomy", "autosomal-trisomy"),
		default="mixed", help="Draw from all gains and losses or from a selected type of trisomy.")
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	scenario_label = args.scenario if args.scenario != "mixed" else None
	outfile = bptools.make_outfile(scenario_label, f"{args.num_choices}_choices")
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == "__main__":
	main()
