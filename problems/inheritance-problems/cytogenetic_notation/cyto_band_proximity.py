#!/usr/bin/env python3

# built-in python modules
import random
import argparse

# external pip modules

# local repo modules
import bptools
import cyto_notation_lib

#======================================
#======================================
# Non-overlapping bands from selected arms in the UCSC GRCh38 cytoband table.
# https://hgdownload.soe.ucsc.edu/goldenPath/hg38/database/cytoBand.txt.gz
BANDS_BY_ARM = {
	"1p": "11.1 11.2 12 13.1 13.2 13.3 21.1 21.2 21.3 22.1 22.2 22.3 31.1 31.2 31.3 "
		"32.1 32.2 32.3 33 34.1 34.2 34.3 35.1 35.2 35.3 36.11 36.12 36.13 "
		"36.21 36.22 36.23 36.31 36.32 36.33",
	"2q": "11.1 11.2 12.1 12.2 12.3 13 14.1 14.2 14.3 21.1 21.2 21.3 22.1 22.2 22.3 "
		"23.1 23.2 23.3 24.1 24.2 24.3 31.1 31.2 31.3 32.1 32.2 32.3 33.1 33.2 33.3 "
		"34 35 36.1 36.2 36.3 37.1 37.2 37.3",
	"4p": "11 12 13 14 15.1 15.2 15.31 15.32 15.33 16.1 16.2 16.3",
	"4q": "11 12 13.1 13.2 13.3 21.1 21.21 21.22 21.23 21.3 22.1 22.2 22.3 23 24 25 "
		"26 27 28.1 28.2 28.3 31.1 31.21 31.22 31.23 31.3 32.1 32.2 32.3 33 34.1 34.2 34.3 35.1 35.2",
	"7q": "11.1 11.21 11.22 11.23 21.11 21.12 21.13 21.2 21.3 22.1 22.2 22.3 31.1 "
		"31.2 31.31 31.32 31.33 32.1 32.2 32.3 33 34 35 36.1 36.2 36.3",
}

#======================================
#======================================
def build_question_text(chromosome: str, arm: str, target: str) -> str:
	"""
	Create a question string with varied phrasing.

	Args:
		chromosome (str): Chromosome identifier.
		arm (str): 'p' or 'q'.
		target (str): 'distal' or 'proximal'.

	Returns:
		str: Question text.
	"""
	if target == "distal":
		target_text = "most distal (farthest from the centromere)"
	else:
		target_text = "most proximal (closest to the centromere)"

	return f"On the {cyto_notation_lib.ARMS[arm]} arm of chromosome {chromosome}, which band is {target_text}?"

#======================================
#======================================
def generate_question_data(num_choices: int) -> tuple[str, list[str], str]:
	"""
	Generate the question text, choices, and answer for band ordering.

	Args:
		num_choices (int): Number of answer choices to provide.

	Returns:
		tuple: (question_text, choices_list, answer_text)
	"""
	if not 2 <= num_choices <= len(bptools.letters):
		raise ValueError(f"Band-order questions require between 2 and {len(bptools.letters)} choices.")
	arms = [(label, bands.split()) for label, bands in BANDS_BY_ARM.items()]
	label, bands = random.choice([(label, bands) for label, bands in arms if len(bands) >= num_choices])
	chromosome, arm = label[:-1], label[-1]
	band_list = [cyto_notation_lib.parse_band(label + band)[2] for band in random.sample(bands, num_choices)]
	target = random.choice(["distal", "proximal"])
	choices_list, answer_text = band_choices(chromosome, arm, band_list, target)
	question_text = build_question_text(chromosome, arm, target)
	return question_text, choices_list, answer_text


def band_choices(chromosome: str, arm: str, bands: list[cyto_notation_lib.Cytoband],
		target: str) -> tuple[list[str], str]:
	# Tuples compare region, band, then the digits within the band, in that order.
	answer_band = max(bands) if target == "distal" else min(bands)
	choices = [cyto_notation_lib.band_html(cyto_notation_lib.band_to_text(chromosome, arm, band), compare=True)
		for band in bands]
	return choices, choices[bands.index(answer_band)]

#======================================
#======================================
def write_question(N: int, args: argparse.Namespace) -> bptools.item_types.MC:
	"""
	Generate a formatted multiple-choice question.

	Args:
		N (int): Question number.
		args (argparse.Namespace): Parsed command-line arguments.

	Returns:
		str: Formatted question string.
	"""
	question_text, choices_list, answer_text = generate_question_data(args.num_choices)
	complete_question = bptools.formatBB_MC_Question(
		N,
		question_text,
		choices_list,
		answer_text,
	)
	return complete_question

#=====================
def parse_arguments() -> argparse.Namespace:
	"""
	Parse command-line arguments for the script.

	Returns:
		argparse.Namespace: Parsed arguments.
	"""
	parser = bptools.make_arg_parser(
		description="Generate cytogenetic band-order questions."
	)
	parser = bptools.add_choice_args(parser, default=5)
	args = parser.parse_args()
	return args

#======================================
#======================================
def main() -> None:
	"""
	Main function that orchestrates question generation and file output.
	"""
	args = parse_arguments()
	outfile = bptools.make_outfile(f"{args.num_choices}_choices")
	bptools.collect_and_write_questions(write_question, args, outfile)

#======================================
#======================================
if __name__ == '__main__':
	main()

## THE END
