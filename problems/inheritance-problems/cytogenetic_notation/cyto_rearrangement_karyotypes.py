#!/usr/bin/env python3
"""Ask students to interpret structural chromosome changes."""

import random
import argparse

import bptools
import cyto_notation_lib

# Breakpoints from the disorder bank and ISCN 2024 sections 5.4 and 5.5.
# https://doi.org/10.1159/000538512
EXAMPLES = (
	("del", ("5",), ("p15.2",)),
	("del", ("5",), ("q13",)),
	("del", ("5",), ("q13", "q13")),
	("dup", ("1",), ("p34", "p31")),
	("dup", ("1",), ("p31", "p34")),
	("inv", ("3",), ("p13", "q21")),
	("inv", ("3",), ("q21", "q26.2")),
	("inv", ("2",), ("p23", "p13")),
	("t", ("2", "5"), ("p23", "p13.3")),
	("t", ("2", "5"), ("q21", "q31")),
	("rob", ("13", "21"), ("q10", "q10")),
)


def question_data(
		code: str, chromosomes: tuple[str, ...], breakpoints: tuple[str, ...], num_choices: int,
) -> tuple[str, list[str], str]:
	event = cyto_notation_lib.structural_event(code, chromosomes, breakpoints)
	answer = cyto_notation_lib.event_description_html(event)
	# Read a different known locus or mistake one kind of structural change for another.
	alternates = [example for example in EXAMPLES if example != (code, chromosomes, breakpoints)]
	random.shuffle(alternates)
	# Prefer alternatives that differ only in the breakpoints or segment orientation.
	alternates.sort(key=lambda example: example[:2] != (code, chromosomes))
	distractors = [cyto_notation_lib.event_description_html(cyto_notation_lib.structural_event(*example))
		for example in alternates]
	choices = [answer, *distractors[:num_choices - 1]]
	random.shuffle(choices)
	complement = random.choice(cyto_notation_lib.SEX_COMPLEMENTS)
	# A Robertsonian fusion replaces two normal chromosomes with one derivative.
	count = 45 if code == "rob" else 46
	notation = cyto_notation_lib.karyotype_text(count, complement, event)
	stem = f"{cyto_notation_lib.karyotype_html(notation)}<br />Which rearrangement does this notation describe?"
	return stem, choices, answer


def write_question(N: int, args: argparse.Namespace) -> bptools.item_types.MC:
	code = random.choice(tuple(cyto_notation_lib.STRUCTURAL_EVENTS))
	example = random.choice([entry for entry in EXAMPLES if entry[0] == code])
	stem, choices, answer = question_data(*example, args.num_choices)
	return bptools.formatBB_MC_Question(N, stem, choices, answer)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description="Generate cytogenetic notation questions.")
	bptools.add_choice_args(parser, default=5)
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile()
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == "__main__":
	main()
