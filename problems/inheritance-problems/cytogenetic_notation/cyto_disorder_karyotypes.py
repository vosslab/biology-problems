#!/usr/bin/env python3
"""Generate questions that translate between disorder karyotypes and descriptions."""

import html
import random
import argparse

import yaml

import bptools
import cyto_notation_lib

DATA_FILE = bptools.get_repo_data_path("cytogenetic_disorders.yml")


def load_disorder_data(input_file: str) -> list[dict]:
	with open(input_file, encoding="utf-8") as handle:
		raw_data = yaml.safe_load(handle)
	disorders = []
	for entries in (raw_data or {}).values():
		for name, entry in (entries or {}).items():
			if entry and entry.get("notation"):
				notations = [
						cyto_notation_lib.format_karyotype(cyto_notation_lib.parse_karyotype(notation))
						for notation in entry["notation"]
				]
				disorders.append(dict(entry, name=name, notation=notations))
	if not disorders:
		raise ValueError("No disorders with notation entries found.")
	return disorders


def choose_notation(notations: list[str], prefer_mosaic: bool) -> str:
	if prefer_mosaic:
		mosaic = [notation for notation in notations if "/" in notation]
		if mosaic:
			return random.choice(mosaic)
	return random.choice(notations)


def describe(notation: str, *, styled: bool = False) -> str:
	return cyto_notation_lib.describe_karyotype(cyto_notation_lib.parse_karyotype(notation), styled=styled)


def _nearby_notations(cells: list[cyto_notation_lib.CellLine]) -> list[str]:
	"""Supply targeted reading errors, including for small custom banks."""
	alternatives = []
	for index, (count, complement, events, samples) in enumerate(cells):
		changes = []
		# For a single line with unaffected sex chromosomes, misread X or Y and update the total.
		if len(cells) == 1 and not any("X" in event or "Y" in event for event in events):
			for token in ("X", "XX", "XY", "XXX", "XXY", "XYY"):
				if token != complement and (not events or len(token) == len(complement)):
					changes.append((count + len(token) - len(complement), token, events, samples))
		if len(events) == 1 and events[0][:1] in ("+", "-") and events[0][1:] in cyto_notation_lib.AUTOSOMES:
			sign, chromosome = events[0][0], int(events[0][1:])
			# Misread the affected chromosome as its neighbor.
			nearby = chromosome + 1 if chromosome < 22 else chromosome - 1
			changes.append((count, complement, (f"{sign}{nearby}",), samples))
			delta = 1 if sign == "+" else -1
			# Read the event correctly but omit the gain or loss from the total.
			changes.append((count - delta, complement, events, samples))
			# Confuse an extra copy with a missing copy and read the count accordingly.
			opposite = "-" if sign == "+" else "+"
			changes.append((count - 2 * delta, complement, (f"{opposite}{chromosome}",), samples))
		for event in events:
			if event.startswith("del("):
				# Confuse a deletion extending to the tip with one bounded by two breaks.
				code, chromosomes, (first, *remaining) = cyto_notation_lib.parse_structural_event(event)
				breakpoints = (first,) if remaining else (first, first)
				alternate = cyto_notation_lib.structural_event(code, chromosomes, breakpoints)
				updated_events = tuple(alternate if change == event else change for change in events)
				changes.append((count, complement, updated_events, samples))
			elif event.startswith("rob("):
				# Overlook that the fusion replaces two chromosomes with one.
				changes.append((count + 1, complement, events, samples))
				for gain in events:
					if gain.startswith("+"):
						# Describe the balanced carrier by omitting the whole-chromosome gain.
						updated_events = tuple(change for change in events if change != gain)
						changes.append((count - 1, complement, updated_events, samples))
		for change in changes:
			updated = [*cells]
			updated[index] = change
			alternatives.append(cyto_notation_lib.format_karyotype(updated))
		if len(cells) > 1:
			# Report one mosaic line as if it were the only line.
			alternatives.append(cyto_notation_lib.karyotype_text(count, complement, *events))
	if len(cells) == 2 and all(cell[3] is not None for cell in cells):
		# Associate each metaphase count with the other cell line.
		first, second = cells
		alternatives.append(cyto_notation_lib.format_karyotype([
			(*first[:3], second[3]),
			(*second[:3], first[3]),
		]))
	return alternatives


def distractor_pool(correct: str, description: str, notations: list[str]) -> dict[str, str]:
	"""Index alternatives by what the notation says, including equivalent mosaics."""
	cells = cyto_notation_lib.parse_karyotype(correct)
	candidates = list(dict.fromkeys([*_nearby_notations(cells), *notations]))
	random.shuffle(candidates)
	structural_codes = {event.split("(", 1)[0] for event in cells[0][2] if "(" in event}
	# Match the line count and structural event type where possible.
	candidates.sort(key=lambda candidate: (
		candidate.count("/") != correct.count("/"),
		candidate.count("[") != correct.count("["),
		not any(f",{code}(" in candidate for code in structural_codes),
	))
	pool = {}
	for candidate in candidates:
		candidate_description = describe(candidate)
		if candidate_description != description:
			pool.setdefault(candidate_description, candidate)
	return pool


def write_question_from_entry(
		N: int, args: argparse.Namespace, entry: dict, disorders: list[dict],
) -> bptools.item_types.MC:
	target = choose_notation(entry["notation"], args.prefer_mosaic)
	description = describe(target)
	notations = [notation for disorder in disorders for notation in disorder["notation"]]
	alternatives = list(distractor_pool(target, description, notations).values())[:args.num_choices - 1]
	if not alternatives:
		raise ValueError(f"No distinct distractors for {target}; add more karyotypes to the input bank.")

	name = html.escape(entry["name"])
	description_html = describe(target, styled=True)
	if args.question_mode == "notation_to_description":
		stem = f"{name}<br />{cyto_notation_lib.karyotype_html(target)}<br />Which description matches the karyotype?"
		answer = description_html
		choices = [answer, *(describe(notation, styled=True) for notation in alternatives)]
	else:
		stem = f"{name}<br />{description_html}.<br />Which notation matches the karyotype?"
		answer = cyto_notation_lib.karyotype_html(target)
		choices = [answer, *(cyto_notation_lib.karyotype_html(notation) for notation in alternatives)]
	random.shuffle(choices)
	return bptools.formatBB_MC_Question(N, stem, choices, answer)


def write_question(N: int, args: argparse.Namespace) -> bptools.item_types.MC:
	disorders = load_disorder_data(args.input_file)
	return write_question_from_entry(N, args, random.choice(disorders), disorders)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description="Generate cytogenetic notation disorder questions.")
	bptools.add_choice_args(parser, default=5)
	parser.add_argument(
		"-i", "--input", dest="input_file", default=DATA_FILE,
		help="YAML file containing cytogenetic disorder data.",
	)
	parser.add_argument(
		"--notation-to-description", dest="question_mode",
		action="store_const", const="notation_to_description",
		help="Ask for the best description given a notation.",
	)
	parser.add_argument(
		"--description-to-notation", dest="question_mode",
		action="store_const", const="description_to_notation",
		help="Ask for the notation given a description.",
	)
	parser.set_defaults(question_mode="description_to_notation")
	parser.add_argument(
		"--prefer-mosaic", dest="prefer_mosaic",
		action="store_true", help="Prefer mosaic notations when available.",
	)
	parser.add_argument(
		"--no-prefer-mosaic", dest="prefer_mosaic",
		action="store_false", help="Do not prefer mosaic notations.",
	)
	parser.set_defaults(prefer_mosaic=True)
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	direction = "notation-to-description" if args.question_mode == "notation_to_description" else None
	outfile = bptools.make_outfile(direction, f"{args.num_choices}_choices")
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == "__main__":
	main()
