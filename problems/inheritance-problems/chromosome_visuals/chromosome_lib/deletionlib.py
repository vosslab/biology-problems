"""Build deletion-mapping scenarios and complementation questions."""

import argparse
import collections.abc
import math
import random
import textwrap
import time

import bptools
import chromosome_lib.visuallib as visuallib

DELETION_MAP_LEGEND = (
	'<p style="color: #000; background-color: #fff; margin: 0 0 6px;">'
	'Colored regions mark deleted DNA; gray regions show DNA that remains.</p>'
)
COMPLEMENTATION_LEGEND = (
	'<p style="color: #000; background-color: #fff; margin: 6px 0;">'
	'<strong>+</strong> = complementation (wild-type phenotype); '
	'<strong>&minus;</strong> = failure to complement '
	'(mutant phenotype; the deletion uncovers the mutation).</p>'
)

#==========================================================
#==========================================================
def generate_random_gene_order(num_genes: int) -> list[str]:
	"""Sample distinct loci and orient the smaller end letter to the left."""
	letters = list('ABCDEFGHJKMPQRSTWXYZ')
	random.shuffle(letters)
	gene_order = letters[:num_genes]
	random.shuffle(gene_order)
	if gene_order[0] > gene_order[-1]:
		gene_order.reverse()
	return gene_order


def generate_random_mc_distractors(gene_order: list[str], num_choices: int,
		*, keep_first: bool = False) -> tuple[list[str], str]:
	"""Generate neighboring swaps, preserving the first locus for legacy questions."""
	max_choices = math.factorial(len(gene_order) - int(keep_first))
	if num_choices > max_choices:
		raise ValueError(f'At most {max_choices} choices are available with this gene order.')
	orders = {tuple(gene_order)}
	for attempt in range(1000):
		if len(orders) >= num_choices:
			break
		order = list(random.choice(list(orders)))
		# An adjacent swap models misreading the positions of neighboring genes.
		index = 1 if attempt == 0 and not keep_first else random.randint(
			2 if keep_first else 1, len(order) - 1)
		order[index - 1], order[index] = order[index], order[index - 1]
		orders.add(tuple(order))
	if len(orders) < num_choices:
		raise ValueError(
			f'Generated {len(orders)} of {num_choices} choices with {len(gene_order)} genes '
			f'after 1000 attempts. Maximum possible is {max_choices}.'
		)
	choices = sorted({format_choice(list(order)) for order in orders})
	return choices, format_choice(gene_order)

#==========================================================
#==========================================================
def generate_deletions(gene_order: list[str]) -> list[list[str]]:
	min_deletions_list = None
	valid_sets = 0
	while valid_sets < 3:
		deletions_list = generate_deletions_sub(gene_order)
		# Each gene needs a distinct pattern to identify its position on the map.
		profiles = {tuple(gene in row for row in deletions_list) for gene in gene_order}
		if len(profiles) != len(gene_order):
			continue
		valid_sets += 1
		if min_deletions_list is None or len(deletions_list) < len(min_deletions_list):
			min_deletions_list = deletions_list
	return min_deletions_list

#==========================================================
#==========================================================
def generate_deletions_sub(gene_order: list[str]) -> list[list[str]]:
	"""
	Generates a list of deletions such that:
	1. All possible neighboring pairs of genes are covered.
	2. All possible split pairs (pairs split by deletions) are included.

	Args:
		gene_order (list[str]): The original list of genes in their current order.

	Returns:
		list[list[str]]: A list of deletions, where each deletion is a sublist of genes.
	"""
	# Number of genes in the gene order
	num_genes = len(gene_order)

	# Total number of neighboring gene pairs to be covered
	required_gene_pairs = num_genes - 1

	# Minimum and maximum sizes for deletions
	min_deletion_size = 2
	upper_limit = int(math.sqrt(num_genes)*2) + 1
	upper_limit = max(5, upper_limit)
	max_deletion_size = min(num_genes - 1, upper_limit)

	# Dictionaries to track progress
	split_gene_pairs = {}  # Tracks pairs of genes split by deletions
	used_gene_pairs = {}   # Tracks neighboring pairs of genes within deletions
	deletions_list = []    # List to store all generated deletions

	# Iteration counter to avoid infinite loops (can be useful for debugging)
	iterations = 0

	# Generate deletions until all required pairs are covered
	while len(split_gene_pairs) < required_gene_pairs or len(used_gene_pairs) < required_gene_pairs:
		iterations += 1

		# Decide the size of the deletion
		if random.random() < 0.1:  # 10% chance to use any size within range
			deletion_size = random.randint(min_deletion_size, max_deletion_size)
		elif num_genes > 4 and random.random() < 0.7:  # 70% chance for larger deletions
			deletion_size = random.randint(min_deletion_size + 2, max_deletion_size)
		else:  # Default case for medium-sized deletions
			deletion_size = random.randint(min_deletion_size + 1, max_deletion_size)

		# Choose a random starting point for the deletion
		deletion_start = random.randint(0, num_genes - deletion_size)

		# Extract the genes for the current deletion
		deletion = gene_order[deletion_start:deletion_start + deletion_size]

		# Call the function
		new_pairs = add_new_pairs(
			gene_order, deletion_start, deletion_size, split_gene_pairs, used_gene_pairs
		)

		# Sort the deletion to ensure consistent order
		deletion.sort()

		# Add the deletion to the list if it adds new information and is not a duplicate
		if new_pairs > 0 and deletion not in deletions_list:
			deletions_list.append(deletion)
			#print(f"New Deletion #{len(deletions_list)}: {deletion}")

	# Print summary of results
	#print("")
	#print(f"Total neighboring gene pairs used: {len(used_gene_pairs)}")
	#print(f"Total split gene pairs included: {len(split_gene_pairs)}\n")

	return deletions_list

#==========================================================
#==========================================================
def add_new_pairs(
	gene_order: list[str], start: int, size: int,
	split_gene_pairs: dict, used_gene_pairs: dict
) -> int:
	"""
	Adds both split pairs (pairs split by a deletion) and neighboring pairs (within the deletion)
	to their respective dictionaries, and tracks how many new pairs were added.

	Args:
		gene_order (list[str]): The original list of genes.
		start (int): The starting index of the deletion.
		size (int): The size of the deletion.
		split_gene_pairs (dict): Dictionary tracking pairs split by deletions.
		used_gene_pairs (dict): Dictionary tracking neighboring pairs used in deletions.

	Returns:
		int: The total number of new pairs (split + neighboring) added to the dictionaries.
	"""
	new_pairs = 0

	# Step 1: Add split gene pairs (pairs split by this deletion)
	# Check the pair before the deletion
	if start > 0:  # Ensure we don't go out of bounds
		pair = gene_order[start - 1] + gene_order[start]
		if pair not in split_gene_pairs:
			split_gene_pairs[pair] = True
			new_pairs += 1

	# Check the pair after the deletion
	if start + size < len(gene_order):  # Ensure we don't go out of bounds
		pair = gene_order[start + size - 1] + gene_order[start + size]
		if pair not in split_gene_pairs:
			split_gene_pairs[pair] = True
			new_pairs += 1

	# Step 2: Add neighboring pairs within the deletion
	deletion = gene_order[start:start + size]
	for i in range(len(deletion) - 1):
		pair = deletion[i] + deletion[i + 1]
		if pair not in used_gene_pairs:
			used_gene_pairs[pair] = True
			new_pairs += 1

	return new_pairs

#==========================================================
#==========================================================
def color_deletion_name(deletion_text: str, deletion_key_str: str, deletion_colors: dict) -> str:
	"""
	Applies a unique color to a deletion's text based on its key.

	Args:
		deletion_text (str): The text to be colored (e.g., "Del #3: A, B, and C").
		deletion_key_str (str): The string key for the deletion (e.g., "ABC").
		deletion_colors (dict): A dictionary mapping deletion keys to colors.

	Returns:
		str: The HTML-formatted string with the appropriate color applied.
	"""
	# Wrap the text in a span with the corresponding color
	return f'<span style="color: #{deletion_colors[deletion_key_str]}; font-weight: bold;">{deletion_text}</span>'

#==========================================================
#==========================================================
def make_html_table(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str], *, include_legend: bool = True) -> str:
	CELL_W = 60
	FLANK_W = 18
	ROW_H = 25
	columns = [None, *gene_order, None]
	retained_style = (
		f'box-sizing: border-box; height: {ROW_H}px; background-color: #b8c0c8; '
		'border-top: 2px solid #161b20; border-bottom: 2px solid #161b20; '
	)
	deleted_style = 'box-sizing: border-box; height: 11px; '

	table = DELETION_MAP_LEGEND if include_legend else ''
	table += '<table style="border-collapse: separate; border-spacing: 0; '
	table += 'border: 1px solid #c9cdd2; color: #000; background-color: #fff;">'
	table += '<tr><th style="width: 70px; padding: 4px;"></th>'

	# Header for gene labels, gene order is unknown so just numbers
	for column, gene in enumerate(columns):
		if gene is None:
			table += f'<th style="width: {FLANK_W}px; padding: 0; background-color: #f6f7f8;"></th>'
			continue
		table += f'<th style="box-sizing: border-box; text-align: center; width: {CELL_W}px; '
		table += 'padding: 4px 2px; border-right: 1px solid #d7dce1; '
		table += f'font-size: 14px; white-space: nowrap; background-color: #f6f7f8;">Gene {column}</th>'
	table += '</tr>'

	# Rows for deletions
	for i, deletion in enumerate(deletions_list):
		# Generate a deletion key string (e.g., "ABC")
		deletion_key_str = ''.join(sorted(deletion))

		# Row header for each deletion
		colored_deletion_name = color_deletion_name(f"Del #{i+1}", deletion_key_str, deletion_colors)
		table += '<tr><th style="text-align: center; font-size: 14px; '
		table += f'padding: 4px 6px; white-space: nowrap;">{colored_deletion_name}</th>'

		for column, gene in enumerate(columns):
			cell_width = FLANK_W if gene is None else CELL_W
			if gene in deletion:
				style = deleted_style + f'background-color: #{deletion_colors[deletion_key_str]}; '
			else:
				# Anchor texture to the gene column so retained material matches across rows.
				offset = 0 if column == 0 else FLANK_W + (column - 1) * CELL_W
				style = retained_style + visuallib.chromatin_texture_style(
					background_position=f'0 0, -{offset}px 0')
				if column == 0 or columns[column - 1] in deletion:
					style += 'border-left: 2px solid #161b20; '
				if column == len(columns) - 1 or columns[column + 1] in deletion:
					style += 'border-right: 2px solid #161b20; '
				if column == 0:
					style += 'border-radius: 5px 0 0 5px; '
				elif column == len(columns) - 1:
					style += 'border-radius: 0 5px 5px 0; '
			table += f'<td style="width: {cell_width}px; padding: 2px 0; vertical-align: middle; '
			if gene is None:
				table += f'min-width: {FLANK_W}px; '
			else:
				table += 'border-right: 1px solid #d7dce1; '
			table += '">'
			table += f'<div style="{style}"></div></td>'

		table += '</tr>'
	table += '</table>'
	return table

#==========================================================
#==========================================================
def make_complementation_table(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str], *, include_legend: bool = True) -> str:
	"""Render alphabetized mutation tests, with minus for genes uncovered by each deletion."""
	genes = sorted(gene_order)
	cell_style = 'border: 1px solid #c9cdd2; padding: 5px 12px; text-align: center; '
	table = '<table style="border-collapse: collapse; color: #000; '
	table += 'background-color: #fff; font-size: 15px;">'
	table += '<caption style="text-align: left; padding: 0 0 6px; '
	table += 'font-weight: bold;">Complementation tests</caption>'
	table += f'<tr><th scope="col" style="{cell_style}background-color: #f6f7f8;">Deletion</th>'
	for gene in genes:
		table += f'<th scope="col" style="{cell_style}background-color: #f6f7f8; '
		table += f'font-family: monospace;">{gene}</th>'
	table += '</tr>'
	for i, deletion in enumerate(deletions_list):
		key = ''.join(sorted(deletion))
		label = color_deletion_name(f'Del #{i+1}', key, deletion_colors)
		red, green, blue = (int(deletion_colors[key][j:j+2], 16) for j in (0, 2, 4))
		deleted_fill = f'rgba({red}, {green}, {blue}, 0.12)'
		table += f'<tr><th scope="row" style="{cell_style}white-space: nowrap;">{label}</th>'
		for gene in genes:
			# ASCII minus also survives the image exporter's table descriptions.
			symbol = '-' if gene in deletion else '+'
			fill = deleted_fill if gene in deletion else '#fff'
			table += f'<td style="{cell_style}color: #000; background-color: {fill}; '
			table += f'font-family: monospace; font-weight: bold; font-size: 18px;">{symbol}</td>'
		table += '</tr>'
	table += '</table>'
	if include_legend:
		table += COMPLEMENTATION_LEGEND
	return table

#==========================================================
#==========================================================
def _make_complementation_panels(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str]) -> str:
	"""Show the deletion map beside the complementation table."""
	map_panel = '<p style="font-size: 15px; font-weight: bold; margin: 0 0 6px;">Deletion map</p>'
	map_panel += make_html_table(gene_order, deletions_list, deletion_colors, include_legend=False)
	panels = [map_panel, make_complementation_table(
		gene_order, deletions_list, deletion_colors, include_legend=False)]
	return (DELETION_MAP_LEGEND
		+ '<div style="display: flex; flex-wrap: wrap; align-items: flex-start; '
		'gap: 16px; color: #000; background-color: #fff;">'
		+ ''.join('<div style="min-width: 0; max-width: 100%; overflow-x: auto;">'
			+ panel + '</div>' for panel in panels)
		+ '</div>' + COMPLEMENTATION_LEGEND)

#==========================================================
#==========================================================
def list2text(mylist: list[str]) -> str:
	"""
	Converts a list of strings into a human-readable text format with an Oxford comma.

	If the list has more than two elements, it adds commas between elements and inserts
	"and" before the last element, ensuring an Oxford comma is included. For a list of
	exactly two elements, it joins them with "and". For an empty list or a single element,
	it returns an empty string or the single element respectively.

	Args:
		mylist (list[str]): A list of strings to convert into human-readable text.

	Returns:
		str: The human-readable string representation of the list.
	"""
	# Handle lists with more than two elements (include an Oxford comma)
	if len(mylist) > 2:
		return f"{', '.join(mylist[:-1])}, and {mylist[-1]}"

	# Handle lists with exactly two elements
	elif len(mylist) == 2:
		return f"{mylist[0]} and {mylist[1]}"

	# Return an empty string for empty lists
	elif len(mylist) == 0:
		return ""

	# For a single element, return the element itself
	else:
		return mylist[0]


#==========================================================
#==========================================================
def format_choice(gene_list: list[str]) -> str:
	"""
	Formats a gene order into a readable multiple-choice option with a monospace font for the gene sequence.

	Args:
		gene_list (list[str]): A list of genes in a specific order.

	Returns:
		str: A formatted choice string combining the gene sequence and gene description.
	"""
	# Monospace font using <span>
	gene_sequence = "<strong><span style='font-family: monospace;'>"
	if len(gene_list) >= 10:
		gene_sequence += f"{insertCommas(''.join(gene_list), 4)}</span></strong>"
	else:
		gene_sequence += f"{''.join(gene_list)}</span></strong>"
	gene_sequence += f":&nbsp;&nbsp; <i>gene order of {list2text(gene_list)}</i>"
	return gene_sequence

#==========================================================
#==========================================================
def describe_deletions(gene_order: list[str], num_genes_word: str, num_deletions: int) -> str:
	"""Describe the chromosome and the number of deletions before presenting the results."""
	gene_names = list2text(sorted(gene_order))
	deletion_count = f"{bptools.number_to_cardinal(num_deletions)} ({num_deletions})"
	text = (
		f"<p>There are {num_genes_word} genes, {gene_names}, closely linked in a single chromosome. "
		"However, their order is unknown. "
		f"In the region, {deletion_count} deletions have been identified. "
	)
	return text


#==========================================================
def describe_answer_kind(num_genes_word: str, *, english_word: bool) -> str:
	"""Tell students whether their gene order spells a word."""
	if english_word:
		return (
			"<p><strong>Hint</strong>: The correct answer is an "
			f"<em>English dictionary word</em> of length {num_genes_word}.</p> "
		)
	return (
		"<p><strong>Hint</strong>: The correct answer is a "
		f"<em>random sequence of {num_genes_word} letters</em>.</p> "
	)


#==========================================================
def write_question_text(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str], *, english_word: bool, question_type: str) -> str:
	"""Ask for the left-to-right gene order using the chromosome map and complementation table."""
	num_genes = len(gene_order)
	num_genes_word = f"{bptools.number_to_cardinal(num_genes)} ({num_genes})"
	question = _make_complementation_panels(gene_order, deletions_list, deletion_colors)
	question += describe_deletions(gene_order, num_genes_word, len(deletions_list))
	question += (
		"Each column of the complementation table tests a recessive mutation "
		"in one gene against each deletion on the homologous chromosome.</p>"
	)
	if question_type == 'fib':
		question += (
			f"<p><strong>Requirement</strong>: Enter all {num_genes_word} gene letters "
			"in order without spaces or commas. "
			"For example, enter ABCD for the order A-B-C-D.</p>"
		)
	question += describe_answer_kind(num_genes_word, english_word=english_word)
	question += "<p>What is the order of the genes from left to right on the deletion map?</p>"
	if '\n' in question:
		raise ValueError("New lines are not allowed")
	return question


#==========================================================
#==========================================================
def insertCommas(my_str: str, separate: int = 3) -> str:
	"""
	Inserts commas into a string after every specified number of characters.

	Args:
		my_str (str): The string to modify.
		separate (int): The number of characters between each comma. Default is 3.

	Returns:
		str: The modified string with commas inserted.
	"""
	# Use textwrap.wrap to split the string into chunks of `separate` length
	chunks = textwrap.wrap(my_str, separate)
	# Join the chunks with commas
	return ','.join(chunks)


#==========================================================
#==========================================================
def shuffle_and_color_deletions(deletions: list[list[str]]) -> dict[str, str]:
	"""Randomize the order and assign one color to each deletion."""
	random.shuffle(deletions)
	color_wheel = None
	while color_wheel is None:
		try:
			color_wheel = bptools.default_color_wheel(len(deletions))
		except ValueError:
			print("COLOR WHEEL FAIL")
			time.sleep(0.5)
	return {''.join(deletion): color_wheel[index] for index, deletion in enumerate(deletions)}


#==========================================================
def format_complementation_question(number: int, args: argparse.Namespace, gene_order: list[str],
		deletions: list[list[str]],
		generate_mc_distractors: collections.abc.Callable[[list[str], int], tuple[list[str], str]],
		*, english_word: bool) -> object:
	"""Grade the gene order in the displayed direction."""
	colors = shuffle_and_color_deletions(deletions)
	question = write_question_text(gene_order, deletions, colors,
		english_word=english_word, question_type=args.question_type)
	if args.question_type == 'fib':
		return bptools.formatBB_FIB_Question(number, question, [''.join(gene_order)])
	choices, answer = generate_mc_distractors(gene_order, args.num_choices)
	return bptools.formatBB_MC_Question(number, question, choices, answer)


#==========================================================
def make_parser(description: str) -> argparse.ArgumentParser:
	parser = bptools.make_arg_parser(description=description)
	bptools.add_choice_args(parser, default=None)
	bptools.add_difficulty_args(parser)
	parser.add_argument('-g', '--num-genes', metavar='#', type=int, dest='num_genes',
		help='fix the number of genes on the chromosome', default=None)
	bptools.add_question_format_args(parser, types_list=['fib', 'mc'], required=False, default='mc')
	return parser


#==========================================================
def apply_difficulty_defaults(args: argparse.Namespace, *, words: bool) -> argparse.Namespace:
	"""Apply difficulty defaults and validate the gene and choice counts."""
	default_gene_counts = {'easy': 4, 'medium': None if words else 5, 'rigorous': 6}
	if args.num_genes is None:
		args.num_genes = default_gene_counts[args.difficulty]
	if args.num_genes is not None and not 4 <= args.num_genes <= 20:
		raise ValueError('--num-genes must be between 4 and 20.')
	if args.question_type == 'fib':
		if args.num_choices is not None:
			raise ValueError('--num-choices requires multiple choice.')
	else:
		if args.num_choices is None:
			args.num_choices = 6 if args.difficulty == 'rigorous' else 5
		if not 2 <= args.num_choices <= len(bptools.letters):
			raise ValueError(f'--num-choices must be between 2 and {len(bptools.letters)}.')
	return args


#==========================================================
def pick_gene_count(num_genes: int | None) -> int:
	return random.choice((5, 6)) if num_genes is None else num_genes


def gene_count_label(num_genes: int | None) -> str:
	return '05-06_genes' if num_genes is None else f'{num_genes:02d}_genes'
