#!/usr/bin/env python3
"""Generate deletion-map and complementation questions about gene order."""

import argparse
import random

import bptools
import chromosome_lib.deletionlib as deletionlib
import chromosome_lib.deletionwordlib as deletionwordlib


# Each gene-count tuple lists the sizes eligible for a random draw.
DIFFICULTY_PRESETS = {
	'easy': {'genes': (4,), 'word_genes': (4,), 'choices': 3, 'gene_mode': 'random', 'input_mode': 'mc'},
	'medium': {'genes': (6,), 'word_genes': (5, 6), 'choices': 5, 'gene_mode': 'words', 'input_mode': 'fib'},
	'rigorous': {'genes': (9,), 'word_genes': (9,), 'choices': 6, 'gene_mode': 'random', 'input_mode': 'fib'},
	'bonus': {'genes': (20,), 'word_genes': (12,), 'choices': 10, 'gene_mode': 'random', 'input_mode': 'fib'},
}


def get_gene_counts(args: argparse.Namespace) -> tuple[int, ...]:
	if args.num_genes is not None:
		return (args.num_genes,)
	preset = DIFFICULTY_PRESETS[args.difficulty]
	return preset['word_genes' if args.words else 'genes']


def write_question(number: int, args: argparse.Namespace) -> object:
	num_genes = random.choice(get_gene_counts(args))
	if args.words:
		gene_order = list(random.choice(args.word_banks[num_genes]))
		generate_choices = deletionwordlib.generate_mc_distractors
	else:
		gene_order = deletionlib.generate_random_gene_order(num_genes)
		generate_choices = deletionlib.generate_random_mc_distractors
	deletions = deletionlib.generate_deletions(gene_order)
	return deletionlib.format_complementation_question(number, args, gene_order, deletions,
		generate_choices, english_word=args.words)


def parse_arguments() -> tuple[argparse.Namespace, str]:
	parser = deletionlib.make_parser(__doc__)
	bptools.add_difficulty_args(parser, include_bonus=True)
	gene_mode = parser.add_mutually_exclusive_group()
	gene_mode.add_argument('-W', '--words', action='store_true',
		help='make gene orders spell dictionary words')
	gene_mode.add_argument('--random', dest='words', action='store_false',
		help='make gene orders use random letters')
	parser.set_defaults(words=None)
	args = parser.parse_args()
	preset = DIFFICULTY_PRESETS[args.difficulty]
	if args.words is None:
		args.words = preset['gene_mode'] == 'words'
	if args.question_type is None:
		args.question_type = preset['input_mode']
	size_label = args.difficulty.upper() if args.num_genes is None else f'{args.num_genes:02d}_genes'
	gene_counts = get_gene_counts(args)
	if args.question_type == 'mc' and args.num_choices is None:
		args.num_choices = preset['choices']
	try:
		deletionlib.validate_counts(args, gene_counts)
		if args.words:
			if args.question_type == 'mc':
				args.word_banks = {count: deletionwordlib.get_mc_gene_word_bank(count, args.num_choices)
					for count in gene_counts}
			else:
				args.word_banks = {count: deletionwordlib.get_gene_word_bank(count)
					for count in gene_counts}
	except ValueError as error:
		parser.error(str(error))
	return args, size_label


def main() -> None:
	args, size_label = parse_arguments()
	word_label = 'words' if args.words else None
	outfile = bptools.make_outfile(size_label, word_label, args.question_type.upper())
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
