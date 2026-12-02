
# Import built-in Python modules
# Provides functions for interacting with the operating system
import copy
import math
import random
import textwrap
import argparse

# Import external modules (pip-installed)
# No external modules are used here currently

# Import local modules from the project
# Provides custom functions, such as question formatting and other utilities
import bptools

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
def ensure_most_alphabetical(itemlist: list[str]) -> list[str]:
	"""
	Reverses the itemlist if the first element is greater than the last,
	to ensure the list is in its "most alphabetical" form.

	Args:
		itemlist (list[str]): A list of gene identifiers.

	Returns:
		list[str]: The adjusted list.
	"""
	if itemlist[0] > itemlist[-1]:
		itemlist.reverse()
	return copy.copy(itemlist)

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
		'background-image: linear-gradient(to bottom, rgba(255, 255, 255, 0.25), '
		'rgba(255, 255, 255, 0) 45%, rgba(0, 0, 0, 0.16)), '
		'linear-gradient(95deg, transparent 0 5px, '
		'rgba(0, 0, 0, 0.09) 5px 7px, rgba(255, 255, 255, 0.08) 7px 8px, '
		'transparent 8px 18px, '
		'rgba(0, 0, 0, 0.09) 18px 21px, rgba(255, 255, 255, 0.08) 21px 22px, '
		'transparent 22px 29px, '
		'rgba(0, 0, 0, 0.09) 29px 30px, rgba(255, 255, 255, 0.08) 30px 31px, '
		'transparent 31px 46px, '
		'rgba(0, 0, 0, 0.09) 46px 48px, rgba(255, 255, 255, 0.08) 48px 49px, '
		'transparent 49px 59px, '
		'rgba(0, 0, 0, 0.09) 59px 62px, rgba(255, 255, 255, 0.08) 62px 63px, '
		'transparent 63px); background-size: 100% 100%, 79px 100%; '
		'background-origin: border-box; '
		'box-shadow: inset 0 2px 0 rgba(255, 255, 255, 0.55), '
		'inset 0 -3px 0 rgba(0, 0, 0, 0.18); '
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
				style = retained_style + f'background-position: 0 0, -{offset}px 0; '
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
def make_deletion_evidence(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str], evidence_format: str = 'complementation') -> str:
	"""Return the two evidence panels. The legacy list is rendered in the question text."""
	if evidence_format == 'gene-list':
		return ''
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
#====================
# Assertions to verify correctness
assert list2text(list('abcd')) == "a, b, c, and d", \
	"Failed test case with more than 2 elements (Oxford comma required)"
assert list2text(['x', 'y']) == "x and y", \
	"Failed test case with exactly 2 elements"
assert list2text(['z']) == "z", \
	"Failed test case with a single element"
assert list2text([]) == "", \
	"Failed test case with an empty list"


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
def write_question_text(gene_order: list[str], deletions_list: list[list[str]],
		deletion_colors: dict[str, str], english_word: bool, first_letter: bool = False,
		evidence_format: str = 'gene-list', question_type: str = 'fib') -> str:
	"""
	Writes the question about gene order based on the original list and deletions.
	"""
	### write question
	#Genes a, b, c, d, e, and f are closely linked in a chromosome, but their order is unknown.
	#Four deletions in the region are found to uncover recessive alleles of the genes as follows:
	#Deletion 1 uncovers a, d, and f; Deletion?2 uncovers d, e, and f; Deletion?3 uncovers c, d, and e;
	#Deletion 4 uncovers b and c. Which one of the following is the correct order for the genes?

	# Create a sorted copy of the original gene list
	sorted_gene_order = sorted(copy.copy(gene_order))
	sorted_gene_order_str = list2text(sorted_gene_order)

	# Number of genes and deletions (in words and digits)
	num_genes_int = len(gene_order)
	num_genes_word = f"{bptools.number_to_cardinal(num_genes_int)} ({num_genes_int})"
	num_deletions_int = len(deletions_list)
	num_deletions_word = f"{bptools.number_to_cardinal(num_deletions_int)} ({num_deletions_int})"

	# Start building the question text
	question = ""

	# Main description
	question += (
		f"<p>There are {num_genes_word} genes, "
		f"{sorted_gene_order_str}, closely linked in a single chromosome. However, "
		"their order is unknown. "
	)
	question += (
		f"In the region, {num_deletions_word} deletions have been identified. "
	)

	if evidence_format == 'complementation':
		question += (
			"Each column of the complementation table tests a recessive mutation "
			"in one gene against each deletion on the homologous chromosome.</p>"
		)
	else:
		question += "These deletions uncover recessive alleles of the genes as follows:</p><ul>"
		for i, deletion in enumerate(deletions_list):
			deletion_key_str = ''.join(sorted(deletion))
			deletions_word_str = list2text(deletion)
			colored_deletion = color_deletion_name(
				f"Deletion #{i+1}: <strong>{deletions_word_str}</strong>",
				deletion_key_str,
				deletion_colors
			)
			question += f"<li>{colored_deletion}</li>"
		question += "</ul><br/>"

	# Add the standard requirement
	if question_type == 'fib' and evidence_format == 'gene-list':
		question += (
			f"<p><strong>Requirement</strong>: Enter your answer in the blank using only "
			f"{num_genes_word} letters, or one comma every three (3) letters. Do not include "
			"extra commas or spaces in your answer.</p>"
		)
	elif question_type == 'fib':
		question += (
			f"<p><strong>Requirement</strong>: Enter all {num_genes_word} gene letters "
			"in order without spaces or commas. "
			"For example, enter ABCD for the order A-B-C-D.</p>"
		)

	# Add the first-letter hint if enabled
	if evidence_format == 'gene-list' and first_letter:
		question += (
			f"<p><strong>Hint</strong>: The first gene at the start of the chromosome is "
			f"<strong>Gene {gene_order[0].upper()}</strong>.</p>"
		)

	# Add the word-type hint
	if english_word:
		question += (
			"<p><strong>Hint</strong>: The correct answer is an "
			f"<em>English dictionary word</em> of length {num_genes_word}.</p> "
		)
	else:
		question += (
			"<p><strong>Hint</strong>: The correct answer is a "
			f"<em>random sequence of {num_genes_word} letters</em>.</p> "
		)

	# Add the final question prompt
	if evidence_format == 'complementation':
		question += "<p>What is the order of the genes from left to right on the deletion map?</p>"
	else:
		question += f"<p>What is the correct order of the {num_genes_word} genes?</p>"

	# Check for invalid newlines in the question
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
assert insertCommas('ABCDEF', 2) == "AB,CD,EF"
assert insertCommas('ABCDE', 3) == "ABC,DE"



#==========================================================
#==========================================================
def generate_fib_answer_variations(gene_order: list[str],
		evidence_format: str = 'gene-list') -> list[str]:
	"""
	Generates various answer formats based on the original list of genes.

	Args:
		gene_order (list[str]): The original list of genes.
		evidence_format (str): Whether the diagram fixes the reading direction.

	Returns:
		list[str]: A sorted list of unique answer variations.
	"""
	# Generate the base answer by joining the original list of genes
	base_answer = ''.join(gene_order)
	if evidence_format == 'complementation':
		return [base_answer]

	# Generate various base versions
	base_versions = [
		base_answer,                        # Original gene order
		','.join(gene_order),               # Comma-separated
		insertCommas(base_answer, 3),       # Chunks of 3
		insertCommas(base_answer[::-1], 3)  # Chunks of 3 in reverse order
	]

	# Add the reversed versions of each base version
	all_variations = base_versions[:]
	for version in base_versions:
		all_variations.append(version[::-1])

	# Deduplicate and sort the results
	return sorted(set(all_variations))


#=====================
def add_evidence_args(parser: argparse.ArgumentParser, evidence_format: str) -> None:
	parser.add_argument('-e', '--evidence-format', choices=(evidence_format,),
		default=evidence_format, help=f'use {evidence_format} evidence')
	if evidence_format == 'gene-list':
		parser.add_argument('-F', '--first-letter', dest='first_letter', action='store_true',
			help='give a hint about the first letter in the gene sequence')
	parser.add_argument('-N', '--no-first-letter', dest='first_letter', action='store_false',
		help='omit the first-letter hint')
	parser.set_defaults(first_letter=None)


#=====================
def parse_arguments():
	"""
	Parses command-line arguments for the script.

	Defines and handles all arguments for the script, including:
	- `duplicates`: The number of questions to generate.
	- `num_choices`: The number of answer choices for each question.
	- `question_type`: Type of question (numeric or multiple choice).

	Returns:
		argparse.Namespace: Parsed arguments with attributes `duplicates`,
		`num_choices`, and `question_type`.
	"""
	# Initialize argument parser for command-line options
	parser = argparse.ArgumentParser(description="Generate questions.")

	# Add an argument to specify the number of duplicate questions to generate
	parser.add_argument(
		'-d', '--duplicates', metavar='#', type=int, dest='duplicates',
		help='Number of duplicate runs to do or number of questions to create',
		default=1
	)

	parser.add_argument(
		'-x', '--max-questions', type=int, dest='max_questions',
		default=99, help='Max number of questions'
	)


	# Add an argument to specify the number of answer choices for each question
	parser.add_argument(
		'-c', '--num_choices', type=int, default=5, dest='num_choices',
		help="Number of choices to create."
	)

	# Argument to specify the number of genes to delete on the chromosome
	parser.add_argument(
		'-g', '--num-genes', metavar='#', type=int, dest='num_genes',
		help='number of deleted genes on the chromosome', default=5)

	# Argument to control whether to give a hint about the first letter in the gene sequence
	parser.add_argument(
		'-F', '--first-letter', dest='first_letter', action='store_true',
		help='give a hint about the first letter in the gene sequence')
	parser.add_argument(
		'-N', '--no-first-letter', dest='first_letter', action='store_false',
		help='do not give a hint about the first letter in the gene sequence')
	parser.set_defaults(first_letter=False)

	# Create a mutually exclusive group for question type and make it required
	# The group ensures only one of these options can be chosen at a time
	question_group = parser.add_mutually_exclusive_group(required=True)
	question_group.add_argument(
		'-t', '--type', dest='question_type', type=str, choices=('fib', 'mc'),
		help='Set the question type: fib (numeric) or mc (multiple choice)'
	)
	# Add a shortcut option to set the question format to multiple choice
	question_group.add_argument(
		'-m', '--mc', dest='question_type', action='store_const', const='mc',
		help='Set question format to multiple choice'
	)
	question_group.add_argument(
		'-f', '--fib', dest='question_type', action='store_const', const='fib',
		help='Set question type to fill-in-the-blank (fib)'
	)

	args = parser.parse_args()

	# Validate the number of genes, ensuring it's within the acceptable range
	if args.num_genes < 4:
		raise ValueError("Sorry, you must have at least 4 genes for this program")
	if args.num_genes > 20:
		raise ValueError("Sorry, you can have at most 20 genes for this program")

	max_choices = math.factorial(args.num_genes - 1)  # Fixing the first gene, permute the rest
	if args.num_choices > max_choices:
		raise ValueError(
			f"Cannot generate {args.num_choices} choices with {args.num_genes} genes. Maximum possible is {max_choices}."
		)

	return args
