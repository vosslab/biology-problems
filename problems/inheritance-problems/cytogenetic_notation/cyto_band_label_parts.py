#!/usr/bin/env python3
"""Ask students to interpret the parts of a cytoband label."""

import random
import argparse

import bptools
import cyto_notation_lib

# Two-level subdivisions from the UCSC GRCh38 cytoband table.
# https://hgdownload.soe.ucsc.edu/goldenPath/hg38/database/cytoBand.txt.gz
LABELS = ("1p36.32", "4p15.32", "4q21.23", "4q31.21", "7q11.23", "10q23.32")


def describe_location(region: int | None, band: int, subband: int, subdivision: int | None = None) -> str:
	region_text = cyto_notation_lib.color_text(
		region if region is not None else "unspecified", cyto_notation_lib.REGION_COLOR)
	band_text = cyto_notation_lib.color_text(band, cyto_notation_lib.BAND_COLOR)
	subband_text = cyto_notation_lib.color_text(subband, cyto_notation_lib.SUBBAND_COLOR)
	location = f"Region {region_text}, band {band_text}, sub-band {subband_text}"
	if subdivision is not None:
		location += f", subdivision {cyto_notation_lib.color_text(subdivision, cyto_notation_lib.SUBBAND_COLOR)}"
	return location


def question_data(label: str, num_choices: int) -> tuple[str, list[str], str]:
	_, _, (region, band, suffix) = cyto_notation_lib.parse_band(label)
	subband, subdivision = map(int, suffix)
	combined = region * 10 + band
	answer = describe_location(region, band, subband, subdivision)
	distractors = [
		# Treat the two digits before the dot as one region number.
		describe_location(combined, subband, subdivision),
		# Read only the last digit after the dot and miss the enclosing sub-band.
		describe_location(region, band, subdivision),
		# Treat both digits after the dot as one sub-band number.
		describe_location(region, band, int(suffix)),
	]
	random.shuffle(distractors)
	# Keep another choice with both subdivision levels, even in shorter choice sets.
	combined_band = describe_location(None, combined, subband, subdivision)
	choices = [answer, combined_band, *distractors][:num_choices]
	random.shuffle(choices)
	stem = f"{cyto_notation_lib.band_html(label)}<br />"
	stem += "Which interpretation of this cytoband label is correct?"
	return stem, choices, answer


def write_question(N: int, args: argparse.Namespace) -> bptools.item_types.MC:
	stem, choices, answer = question_data(random.choice(LABELS), args.num_choices)
	return bptools.formatBB_MC_Question(N, stem, choices, answer)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description="Generate cytogenetic sub-band notation questions.")
	bptools.add_choice_args(parser, default=5)
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile()
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == "__main__":
	main()
