#!/usr/bin/env python3

# Standard Library
import math
import random
from fractions import Fraction

# Local repo modules
import bptools
import genemaplib as gml

# Global debug flag
debug = False

# Constants
patterns = (
	"++++aaaa",
	"++aa++aa",
	"++aaaa++",
	"aa++++aa",
	"aa++aa++",
	"aaaa++++",
)

parental_patterns = ('++++aaaa', 'aaaa++++')

#=====================
#=====================
def get_background_context():
	background_text = ''
	background_text += "<h3>Ordered Tetrads in <i>Neurospora crassa</i></h3>"
	background_text += "<h6>Background Information</h6>"
	background_text += (
		"<p><strong><i>Neurospora crassa</i></strong> is an organism that has significantly contributed "
		"to the understanding of genetics. This fungus exhibits a distinctive genetic feature: the "
		"formation of ordered tetrads. These ordered tetrads result "
		"from the typical two rounds of meiotic divisions followed by a single round of mitotic division "
		"within an ascus, resulting in eight ascospores arranged in a predictable sequence. "
		"The position of each ascospore reflects the series of genetic events during cell division, "
		"providing a snapshot of the meiotic process.</p>"
	)
	background_text += (
		"<p>The analysis of these ordered tetrads in <i>Neurospora crassa</i> allows for the "
		"classification of ascospores based on their allele arrangements into different segregation "
		"patterns.</p>"
	)
	background_text += (
		"<p>The central principle in this analysis is the distinction between first-division "
		"and second-division segregation, which is based on the behavior of alleles in the presence "
		"or absence of crossover between a gene and its centromere. "
		"When alleles separate during the first meiotic division, "
		"it indicates first-division segregation. Conversely, "
		"if alleles separate during the second division, this suggests that a crossover event has "
		"occurred, leading to second-division segregation.</p>"
	)
	background_text += (
		"<p>Counting the frequency of second-division segregation events within these ordered tetrads "
		"can provide an estimate of the genetic distance between a gene and its centromere. "
		"This frequency, reflective of the crossover events during meiosis, "
		"is used to calculate the recombination frequency. Such estimates are crucial for constructing "
		"genetic maps, which serve as a guide to the genetic landscape of Neurospora crassa, "
		"enhancing our understanding of genetic linkage and the location of genes relative to "
		"centromeres.</p>"
	)
	return background_text

#=====================
#=====================
def get_formula():
	formula = ''
	formula += "<h6>Distance Formula</h6>"
	formula += ( ''
		+ '<table border="0" style="border-collapse: collapse">'
		+ '<tr><td rowspan="2" style="; vertical-align: middle; text-align: right;">'
		+ 'distance between a gene<br/>and its centromere</td>'
		+ '<td rowspan="2" style="; vertical-align: middle; padding: 10px;">=</td>'
		+ '<td style="border-bottom: 1px solid black; text-align: center">'
		+ '&half; &times; (asci with second-division segregation patterns)'
		+ '</td></tr><tr><td style="border-top: 1px solid black; text-align: center">'
		+ 'total number of asci'
		+ '</td></tr></table>'
	)
	return formula

#===========================================================
#===========================================================
def get_important_tips():
	"""
	Returns the HTML formatted hints for solving the problem.

	Returns:
		str: HTML formatted string with hints.
	"""
	tips = '<h6>Important Answer Guidelines</h6>'
	tips += '<p><ul>'
	tips += '<li><i>Important Tip 1:</i> '
	tips += '  Your calculated distances between each pair of genes should be a whole number. '
	tips += '  Finding a decimal in your answer, such as 5.5, indicates a mistake was made. '
	tips += '  Please provide your answer as a complete number without fractions or decimals.</li>'
	tips += '<li><i>Important Tip 2:</i> '
	tips += '  Your answer should be written as a numerical value only, '
	tips += '  with no spaces, commas, or units such as "cM" or "map units". '
	tips += '  For example, if the distance is fifty one centimorgans, simply write "51".</li>'
	tips += '</ul></p>'
	if gml.is_valid_html(tips) is False:
		print(tips)
		raise ValueError
	return tips

#=====================
#=====================
def split_counts_into_bins(count: int, bins: int = 2) -> list:
	"""Splits a count into random bins and returns a list of counts."""
	bin_list = [0 for _ in range(bins)]
	for _ in range(count):
		bin_num = random.randint(0, bins - 1)
		bin_list[bin_num] += 1
	return bin_list

#=====================
#=====================
def get_asci_counts(distance: float) -> dict:
	"""
	d = count / N / 2 * 100
	count/N = 2 * d/100
	count = d/50 * N
	"""
	gcd = math.gcd(50, int(round(distance*100)))
	total_count = random.randint(3, 29) * 5000 / gcd
	recombinant_count = int(round(total_count * distance // 50))
	if abs(recombinant_count*50/total_count - distance) > 1e-6:
		print(recombinant_count, total_count, recombinant_count/total_count/2, distance)
		return None
	parental_count = int(round(total_count - recombinant_count))
	parent_counts = split_counts_into_bins(parental_count, 2)
	recon_counts = split_counts_into_bins(recombinant_count, 4)
	asci_count_dict = {}
	for i, pattern in enumerate(parental_patterns):
		asci_count_dict[pattern] = int(round(parent_counts[i]))
	recon_patterns = set(patterns)
	recon_patterns -= set(parental_patterns)
	for i, pattern in enumerate(recon_patterns):
		asci_count_dict[pattern] = int(round(recon_counts[i]))
	check_count = sum(asci_count_dict.values())
	if check_count != total_count:
		raise ValueError
	if debug:
		print(asci_count_dict)
	return asci_count_dict

#=====================
#=====================
def generate_html_for_pattern(pattern: str, color_dominant: str, color_recessive: str,
		*, spore_size: int = 40) -> str:
	"""
	Generate an HTML string for a given genetic pattern.

	Args:
	- pattern (str): The pattern of '+' and 'a' representing genetic outcomes.
	- color_dominant (str): The color representing '+'.
	- color_recessive (str): The color representing 'a'.
	- spore_size (int): The side length of each illustrated spore in pixels.

	Returns:
	- str: An HTML string representing the pattern.
	"""
	html_output = ''
	html_output += '<div style="display: inline-block; padding: 7px 18px 9px 38px; '
	html_output += 'border: 2px solid #737A61; '
	html_output += 'border-radius: 18% 7% 11% 4% / 76% 35% 65% 24%; '
	html_output += 'color: #24341D; background-color: #F1F2E5; '
	html_output += 'background-image: linear-gradient(to bottom, rgba(255, 255, 255, 0.8), '
	html_output += 'rgba(255, 255, 255, 0) 48%, rgba(81, 97, 54, 0.15)); '
	html_output += 'box-shadow: inset 0 2px 0 rgba(255, 255, 255, 0.85), '
	html_output += 'inset 0 -3px 0 rgba(69, 94, 37, 0.12);">'
	html_output += '<table border="0" style="border-collapse: separate; '
	html_output += 'border-spacing: 3px 0; padding: 0;"><tr>'
	# Create table cells based on the pattern
	for char in pattern:
		bgcolor = color_dominant if char == char.upper() or char == '+' else color_recessive
		html_output += f'<td width="{spore_size}" height="{spore_size}" '
		html_output += f'style="background-color: #{bgcolor}; min-width: {spore_size}px; padding: 0; '
		html_output += 'border-radius: 15% 50% 30%; border: 1px solid rgba(29, 39, 33, 0.65); '
		html_output += 'background-image: radial-gradient(ellipse at 32% 22%, '
		html_output += 'rgba(255, 255, 255, 0.22), rgba(255, 255, 255, 0) 45%), '
		html_output += 'linear-gradient(to bottom, rgba(255, 255, 255, 0.08), '
		html_output += 'rgba(255, 255, 255, 0) 45%, rgba(0, 0, 0, 0.14)); '
		html_output += 'box-shadow: inset -1px -2px 0 rgba(0, 0, 0, 0.18); '
		html_output += 'text-align: center; vertical-align: middle; '
		html_output += 'color: #f0f0f0; font-family: monospace; font-size: 22px;"> '
		html_output += f'{char} </td> '
	html_output += '</tr></table></div> '
	bptools.is_valid_html(html_output)
	return html_output

#=====================
#=====================
def get_octads_table(asci_count_dict: dict, gene_letter: str, *, two_across: bool = False) -> str:
	"""Show each colored octad beside its count, with one total for the experiment."""
	color_dominant, color_recessive = bptools.default_color_wheel(2)
	octads_per_row = 2 if two_across else 1
	spore_size = 32 if two_across else 40
	octads_table = ''
	octads_table += "<h6>Experimental Data</h6>"
	octads_table += ("<p>In the table below, the six different patterns of ordered asci in "
		"<i>Neurospora crassa</i> are listed along with the counts found in an experiment.</p>")
	count_font = ' font-size: 20px;' if two_across else ''
	octads_table += f'<table style="border: 1px solid black; border-collapse: collapse;{count_font}">'
	header = '<th scope="col" style="padding: 10px; border: 1px solid gray; background-color: lightgray;">'
	octads_table += '<thead><tr>' + (f'{header}Octad</th>{header}Asci<br/>Count</th>' * octads_per_row)
	octads_table += '</tr></thead><tbody>'
	for start in range(0, len(patterns), octads_per_row):
		octads_table += '<tr>'
		for pattern in patterns[start:start + octads_per_row]:
			new_pattern = pattern.replace('a', gene_letter)
			octads_table += '<td style="padding: 6px; border: 1px solid gray; '
			octads_table += 'color: #24341D; background-color: #FFFFFF;">'
			octads_table += generate_html_for_pattern(
				new_pattern, color_dominant, color_recessive, spore_size=spore_size)
			octads_table += '</td><td style="padding: 10px; border: 1px solid gray; text-align: right">'
			octads_table += f'{asci_count_dict[pattern]:,d}&nbsp;</td>'
		octads_table += '</tr>'
	octads_table += '</tbody><tfoot><tr>'
	octads_table += (f'<th scope="row" colspan="{2 * octads_per_row - 1}" style="padding: 10px; '
		'border: 1px solid gray; background-color: lightgray; text-align: right;">TOTAL</th>')
	octads_table += '<td style="padding: 10px; border: 1px solid gray; text-align: center">'
	total_asci_count = sum(asci_count_dict.values())
	octads_table += f'{total_asci_count:,d}'
	octads_table += '</td></tr></tfoot></table>'
	bptools.is_valid_html(octads_table)
	return octads_table

#=====================
#=====================
def get_question_text(gene_letter):
	question_text = ''
	question_text += "<h6>Question</h6>"
	question_text += (
		'<p>Using the numbers of asci for each pattern shown in the table above, '
		+ f'<strong>determine the genetic distance between gene {gene_letter.upper()} and its centromere.</strong></p>'
		)
	return question_text

#=====================
#=====================
def values_to_text(values: list[int], total_count: int) -> str:
	"""Show the selected ascus counts and convert the result to centimorgans."""
	counts = ' + '.join(f'{count:,d}' for count in sorted(values))
	weight = bptools.colorHTMLText('&frac12; &times;', '666666')
	scale = bptools.colorHTMLText(f'&divide; {total_count:,d} &times; 100', '666666')
	distance = Fraction(50 * sum(values), total_count)
	rounded = round(distance, 2)
	result = f'{float(rounded):.2f}'.rstrip('0').rstrip('.')
	relation = '=' if distance == rounded else '&asymp;'
	return f'{weight} <strong>({counts})</strong> {scale} {relation} {result} cM'

#=====================
#=====================
def make_choices(asci_count_dict, num_choices=6):
	choices_set = set()

	total_count = sum(asci_count_dict.values())
	answer_values = []
	for key in asci_count_dict.keys():
		if key not in parental_patterns:
			answer_values.append(asci_count_dict[key])
	answer_text = values_to_text(answer_values, total_count)
	if debug:
		print(f'answer_text={answer_text}')
	choices_set.add(answer_text)

	parent_values = []
	for key in asci_count_dict.keys():
		if key in parental_patterns:
			parent_values.append(asci_count_dict[key])
	parent_text = values_to_text(parent_values, total_count)
	if debug:
		print(f'parent_text={parent_text}')
	choices_set.add(parent_text)

	all_keys = list(asci_count_dict.keys())

	while(len(choices_set) < num_choices):
		num_items = random.randint(2, 4)
		keys_set = set()
		while(len(keys_set) < num_items):
			key = random.choice(all_keys)
			keys_set.add(key)
		values_list = []
		for key in keys_set:
			values_list.append(asci_count_dict[key])
		float_val = sum(values_list)/float(total_count)/2
		if float_val > 0.46:
			continue
		choice_text = values_to_text(values_list, total_count)
		choices_set.add(choice_text)
	return list(choices_set), answer_text

#=====================
def generate_question(N: int, question_type: str, num_choices: int = 6,
		*, two_across: bool = False) -> object | None:
	"""Generate an ordered-ascus question with an optional two-across table."""
	# Set up the genetic distance and calculate asci counts
	# Set precision step based on question type
	precision_step = 0.05 if question_type == 'mc' else 1.0
	base_range = (9, 29)
	# Generate a random distance within the base range and round it to the nearest precision step.
	raw_distance = random.uniform(base_range[0], base_range[1])
	distance = round(raw_distance / precision_step) * precision_step

	asci_count_dict = get_asci_counts(distance)
	if asci_count_dict is None:
		return None  # Skip this question if asci counts are invalid

	# Assemble question components
	background_text = get_background_context()
	formula = get_formula()
	gene_letter = gml.get_gene_letters(1)
	#print(f"GENE LETTER = {gene_letter}")
	octads_table = get_octads_table(asci_count_dict, gene_letter, two_across=two_across)
	question_text = get_question_text(gene_letter)
	full_question = background_text + octads_table + formula + question_text

	# Format question based on type
	if question_type == 'mc':
		choices_list, answer_text = make_choices(asci_count_dict, num_choices)
		random.shuffle(choices_list)
		return bptools.formatBB_MC_Question(N, full_question, choices_list, answer_text)
	else:
		important_tip_text = get_important_tips()
		return bptools.formatBB_NUM_Question(N, full_question + important_tip_text, distance, 0.1, tol_message=False)

#=====================
def parse_arguments():
	parser = bptools.make_arg_parser(
		description="Generate ordered tetrad gene-centromere distance questions."
	)
	parser = bptools.add_choice_args(parser, default=6)
	parser = bptools.add_question_format_args(parser, types_list=['mc', 'num'], required=False, default='mc')
	parser.add_argument('--two-across', action='store_true', help='Show two octads per table row.')
	args = parser.parse_args()
	if not 2 <= args.num_choices <= 6:
		parser.error('number of choices must be between 2 and 6')
	return args


#=====================
def main():
	args = parse_arguments()

	outfile = bptools.make_outfile(args.question_type.upper())

	bptools.collect_and_write_questions(
		lambda N, args: generate_question(N, args.question_type, args.num_choices,
			two_across=args.two_across),
		args,
		outfile,
	)


#===========================================================
#===========================================================
if __name__ == "__main__":
	main()

#THE END
