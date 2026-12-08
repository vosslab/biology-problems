#!/usr/bin/env python3
"""Generate review questions about chromosome banding and chromosome counts."""

import argparse
import random

import bptools


def banding_question() -> tuple[str, list[str], str]:
	"""Vary band positions while holding chromosome and arm lengths constant."""
	short_arm = "".join(random.sample("DDDLL", 5))
	long_arm = "".join(random.sample("DDDDLLL", 7))
	short_shift = short_arm[1:] + short_arm[0]
	long_shift = long_arm[1:] + long_arm[0]
	reference = f"<strong>{long_arm[::-1]} | {short_arm[::-1]}</strong>"
	answer = f"<strong>{short_arm} | {long_arm}</strong>"
	choices = [
		answer,
		# Miss the band shift on the short arm.
		f"<strong>{short_shift} | {long_arm}</strong>",
		# Miss the band shift on the long arm.
		f"<strong>{short_arm} | {long_shift}</strong>",
		# Match the overall length and centromere position alone.
		f"<strong>{short_shift} | {long_shift}</strong>",
	]
	stem = (
		f"<p>Read from its long-arm end, a Giemsa-stained chromosome has the pattern {reference}. "
		"D and L mark dark and light segments. The bar marks the centromere. "
		"The choices show chromosomes short arm first. Which pattern identifies its homolog?</p>"
	)
	return stem, choices, answer


def ploidy_question() -> tuple[str, list[str], str]:
	"""Distinguish whole-set changes from gains or losses of single chromosomes."""
	haploid = random.randint(4, 12)
	diploid = 2 * haploid
	whole_sets = random.choice((3, 4))
	change = random.choice((-1, 1))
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
	choices = ["Cell I only", "Cell II only", "Both cells", "Neither cell"]
	answer = choices[cells.index(aneuploid)]
	return stem, choices, answer


def nondisjunction_question() -> tuple[str, list[str], str]:
	"""Make both meiotic divisions possible, with their distinct gamete counts."""
	haploid = random.randint(4, 12)
	meiosis_i = random.choice((True, False))
	middle_counts = (haploid - 1, haploid + 1) if meiosis_i else (haploid, haploid)
	first, second = middle_counts
	stem = (
		f"<p>During meiosis in a diploid cell with {2 * haploid} chromosomes, one nondisjunction event "
		f"produces gametes with {haploid - 1}, {first}, {second}, and {haploid + 1} chromosomes. "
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


def fusion_choice(first: int, second: int, outcome: str) -> str:
	choice = f"{first} + {second} = {first + second} chromosomes ({outcome})"
	return choice


def gamete_fusion_question() -> tuple[str, list[str], str]:
	"""Compute the zygote count and the copy-number change from the same gametes."""
	haploid = random.randint(4, 12)
	change = random.choice((-1, 1))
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


SCENARIOS = {
	"banding": banding_question,
	"ploidy": ploidy_question,
	"nondisjunction": nondisjunction_question,
	"gamete-fusion": gamete_fusion_question,
}


def write_question(number: int, args: argparse.Namespace) -> bptools.item_types.MC:
	stem, choices, answer = SCENARIOS[args.scenario]()
	random.shuffle(choices)
	return bptools.formatBB_MC_Question(number, stem, choices, answer)


def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	parser.add_argument("-s", "--scenario", choices=tuple(SCENARIOS), required=True,
		help="Select the chromosome skill to practice.")
	return parser.parse_args()


def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile(args.scenario)
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == "__main__":
	main()
