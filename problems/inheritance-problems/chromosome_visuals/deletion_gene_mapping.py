#!/usr/bin/env python3
"""Generate deletion-map and complementation questions about gene order."""

import argparse
import random

import bptools
import chromosome_lib.deletionlib as deletionlib
import chromosome_lib.deletionwordlib as deletionwordlib


def write_question(number: int, args: argparse.Namespace) -> object:
	num_genes = deletionlib.pick_gene_count(args.num_genes)
	if args.words:
		gene_order = list(random.choice(args.word_banks[num_genes]))
		generate_choices = deletionwordlib.generate_mc_distractors
	else:
		gene_order = deletionlib.generate_random_gene_order(num_genes)
		generate_choices = deletionlib.generate_random_mc_distractors
	deletions = deletionlib.generate_deletions(gene_order)
	return deletionlib.format_complementation_question(number, args, gene_order, deletions,
		generate_choices, english_word=args.words)


def parse_arguments() -> argparse.Namespace:
	parser = deletionlib.make_parser(__doc__)
	parser.add_argument('-W', '--words', action='store_true',
		help='make gene orders spell words; Medium mixes five- and six-letter words')
	args = parser.parse_args()
	try:
		deletionlib.apply_difficulty_defaults(args, words=args.words)
		if args.words:
			gene_counts = (5, 6) if args.num_genes is None else (args.num_genes,)
			if args.question_type == 'mc':
				args.word_banks = {count: deletionwordlib.get_mc_gene_word_bank(count, args.num_choices)
					for count in gene_counts}
			else:
				args.word_banks = {count: deletionwordlib.get_gene_word_bank(count)
					for count in gene_counts}
	except ValueError as error:
		parser.error(str(error))
	return args


def make_outfile(args: argparse.Namespace) -> str:
	# The website already publishes banks under these names.
	bank = 'deletion_mutant_words' if args.words else 'deletion_mutant_random'
	gene_count = deletionlib.gene_count_label(args.num_genes)
	return f'bbq-{bank}-{gene_count}-complementation-{args.question_type.upper()}-questions.txt'


def main() -> None:
	args = parse_arguments()
	bptools.collect_and_write_questions(write_question, args, make_outfile(args))


if __name__ == '__main__':
	main()
