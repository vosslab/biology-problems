"""Legacy uncovered-gene-list deletion questions.

The active deletion generators use the deletion map and complementation table.
This module preserves the earlier prose/list questions as their own output path.
"""

import argparse
import collections.abc
import math
import random

import bptools
import chromosome_lib.deletionlib as deletionlib


MEDIUM_WORD_GENE_COUNTS = (5, 6)


#==========================================================
def parse_arguments(*, english_word: bool) -> argparse.Namespace:
	"""Parse legacy-only options after the shared deletion options."""
	parser = deletionlib.make_parser('Generate legacy deletion mapping questions.')
	bptools.add_difficulty_args(parser)
	parser.add_argument('-F', '--first-letter', dest='first_letter', action='store_true',
		help='give a hint about the first letter in the gene sequence')
	parser.add_argument('-N', '--no-first-letter', dest='first_letter', action='store_false',
		help='omit the first-letter hint')
	parser.set_defaults(first_letter=None, question_type='mc')
	args = parser.parse_args()
	if args.num_genes is None:
		default_gene_counts = {'easy': 4, 'medium': None if english_word else 5, 'rigorous': 6}
		args.num_genes = default_gene_counts[args.difficulty]
	if args.question_type == 'mc' and args.num_choices is None:
		args.num_choices = 6 if args.difficulty == 'rigorous' else 5
	gene_counts = MEDIUM_WORD_GENE_COUNTS if args.num_genes is None else (args.num_genes,)
	try:
		deletionlib.validate_counts(args, gene_counts)
	except ValueError as error:
		parser.error(str(error))
	if args.num_choices is not None:
		max_choices = math.factorial(min(gene_counts) - 1)
		if args.num_choices > max_choices:
			parser.error(f'Legacy questions with this gene count support at most {max_choices} choices.')
	if args.first_letter is None:
		args.first_letter = args.difficulty == 'easy'
	return args


#==========================================================
def generate_fib_answer_variations(gene_order: list[str]) -> list[str]:
	"""Accept either chromosome direction and the historic comma spellings."""
	answer = ''.join(gene_order)
	versions = [
		answer,
		','.join(gene_order),
		deletionlib.insertCommas(answer),
		deletionlib.insertCommas(answer[::-1]),
	]
	return sorted({version for form in versions for version in (form, form[::-1])})


#==========================================================

def generate_background_for_deletions(num_genes: int) -> str:
	"""
	Generates a background explanation about using deletion mutants to determine the order of genes.

	Args:
		num_genes (int): The number of genes involved in the problem.

	Returns:
		str: The background explanation as an HTML string.
	"""
	# Convert the number of genes to cardinal text
	cardinal_text = bptools.number_to_cardinal(num_genes)

	# Start with a header
	background_text = '<h4>Using Deletion Mutants to Determine Gene Order</h4>'

	# General introduction about deletion mutants
	background_text += (
		f'<p>Deletion mutants are an essential tool in genetics for uncovering the order of '
		f'{cardinal_text} ({num_genes}) genes on a chromosome. Deletions remove specific regions of '
		f'the chromosome, allowing researchers to observe the effects of the missing genes '
		f'on the phenotype of the organism. This approach is particularly useful for identifying the '
		f'locations of recessive genes, which are only revealed when the corresponding wildtype copies '
		f'are absent.</p>'
	)

	# Context-specific explanation of the test cross with deletion mutants
	background_text += (
		f'<p>In a test cross involving deletion mutants, one parent carries a full-length wildtype chromosome and '
		f'a second chromosome with a deletion, while the other parent is homozygous recessive for all '
		f'{cardinal_text} genes. Offspring inheriting the full-length wildtype chromosome display the dominant phenotype '
		f'for all {cardinal_text} genes in the test cross. '
		f'However, offspring inheriting the chromosome with the deletion will display some recessive traits. '
		'These recessive traits uncover the missing genes in the deleted region. '
		f'By analyzing which genes are uncovered in a series of different '
		f'deletion mutants, the linear order of the genes can be determined.</p>'
	)

	background_text += (
		'<p>In organisms such as <i>Drosophila melanogaster</i>, polytene chromosomes from the salivary '
		'glands provide a physical map for studying deletions. Polytene chromosomes are giant chromosomes '
		'with distinct banding patterns, allowing researchers to directly visualize which regions of the '
		'chromosome are deleted. This visual representation complements the genetic data obtained from test '
		'crosses.</p>'
	)

	# Conclude with the problem's goal
	background_text += (
		f'<p>For this problem, deletion mutants have been generated for a chromosome containing '
		f'{cardinal_text} genes. Your goal is to analyze the phenotypic data resulting from these deletions '
		f'and determine the correct linear order of the genes.</p>'
	)

	return background_text

#===========================================================
#===========================================================
def get_deletion_mutant_steps() -> str:
	"""
	Returns the HTML formatted step-by-step instructions for solving deletion mutant problems.

	Returns:
		str: HTML formatted string with step-by-step instructions.
	"""
	steps = '<h6>Step-by-Step Instructions for Solving Deletion Mutant Problems</h6>'
	steps += '<ul>'
	steps += ' <li>Step 1: Simplify the information.</li>'
	steps += '   <ul><li>List the genes and deletions provided in the question.</li>'
	steps += '   <li>Organize the deletions in a clear table or list format for easier analysis.</li></ul>'
	steps += ' <li>Step 2: Create a template for the gene order.</li>'
	steps += '   <ul><li>Start with placeholders for each gene (e.g., _ _ _ _).</li>'
	steps += '   <li>Insert known genes based on hints (e.g., the first or last gene).</li></ul>'
	steps += ' <li>Step 3: Identify deletions containing the first gene.</li>'
	steps += '   <ul><li>Analyze deletions that include the first gene to determine its neighbors.</li>'
	steps += '   <li>Use deletions that overlap to narrow down adjacent genes.</li></ul>'
	steps += ' <li>Step 4: Analyze deletions containing the next genes.</li>'
	steps += '   <ul><li>Look for deletions that include specific pairs of genes.</li>'
	steps += '   <li>Identify deletions that exclude certain genes to resolve ambiguities.</li></ul>'
	steps += ' <li>Step 5: Verify the answer using all of the listed deletions.</li>'
	steps += ('   <ul><li>Deletion questions can be hard to solve, but once you have an answer, '
		'it is easy to check if it is correct!</li>')
	steps += ('   <li>Go through each deletion and confirm that the proposed gene order matches '
		'the genes included in that deletion.</li>')
	steps += '   <li>If any deletion is inconsistent with the proposed order, your answer is wrong.</li></ul>'
	steps += '</ul>'

	return steps

#==========================================================
#==========================================================
def _format_question(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str], english_word: bool, first_letter: bool,
		question_type: str) -> str:
	num_genes = len(gene_order)
	num_genes_word = f'{bptools.number_to_cardinal(num_genes)} ({num_genes})'
	num_deletions = len(deletions_list)
	question = generate_background_for_deletions(num_genes)
	question += get_deletion_mutant_steps()
	question += deletionlib.describe_deletions(gene_order, num_genes_word, num_deletions)
	question += 'These deletions uncover recessive alleles of the genes as follows:</p><ul>'
	for index, deletion in enumerate(deletions_list, start=1):
		key = ''.join(sorted(deletion))
		deletion_name = deletionlib.color_deletion_name(
			f'Deletion #{index}: <strong>{deletionlib.list2text(deletion)}</strong>',
			key, deletion_colors)
		question += f'<li>{deletion_name}</li>'
	question += '</ul><br/>'
	if question_type == 'fib':
		question += (
			f'<p><strong>Requirement</strong>: Enter your answer in the blank using only '
			f'{num_genes_word} letters, or one comma every three (3) letters. Do not include '
			'extra commas or spaces in your answer.</p>'
		)
	if first_letter:
		question += (
			'<p><strong>Hint</strong>: The first gene at the start of the chromosome is '
			f'<strong>Gene {gene_order[0].upper()}</strong>.</p>'
		)
	question += deletionlib.describe_answer_kind(num_genes_word, english_word=english_word)
	question += f'<p>What is the correct order of the {num_genes_word} genes?</p>'
	if '\n' in question:
		raise ValueError('New lines are not allowed')
	return question


#==========================================================
def write_bank(generate_gene_order: collections.abc.Callable[[int], list[str]],
		generate_mc_distractors: collections.abc.Callable[..., tuple[list[str], str]],
		*, english_word: bool) -> None:
	"""Generate and export a bank of uncovered-gene-list questions."""
	args = parse_arguments(english_word=english_word)

	def write_question(number: int, parsed_args: argparse.Namespace) -> object:
		num_genes = parsed_args.num_genes
		if num_genes is None:
			num_genes = random.choice(MEDIUM_WORD_GENE_COUNTS)
		gene_order = generate_gene_order(num_genes)
		deletions_list = deletionlib.generate_deletions(gene_order)
		deletion_colors = deletionlib.shuffle_and_color_deletions(deletions_list)
		question = _format_question(gene_order, deletions_list, deletion_colors,
			english_word, parsed_args.first_letter, parsed_args.question_type)
		if parsed_args.question_type == 'fib':
			return bptools.formatBB_FIB_Question(
				number, question, generate_fib_answer_variations(gene_order))
		choices, answer = generate_mc_distractors(
			gene_order, parsed_args.num_choices, keep_first=True)
		return bptools.formatBB_MC_Question(number, question, choices, answer)

	size_label = '05-06_genes' if args.num_genes is None else f'{args.num_genes:02d}_genes'
	outfile = bptools.make_outfile(size_label, args.question_type.upper())
	bptools.collect_and_write_questions(write_question, args, outfile)
