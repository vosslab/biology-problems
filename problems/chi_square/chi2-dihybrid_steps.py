#!/usr/bin/env python3
"""Work through a dihybrid chi-square test using one table of offspring counts."""

import random

import bptools
import chisquarelib


ALPHA = 0.05
P_CUTOFFS = (0.01, ALPHA, 0.10, 0.50)


#============================================
def draw_counts() -> tuple:
	"""Generate positive counts with a clear decision using the printed table."""
	cutoffs = [chisquarelib.get_critical_value(p, 3) for p in P_CUTOFFS]
	for _ in range(100):
		size = random.randint(10, 20)
		expected = [size * proportion for proportion in (9, 3, 3, 1)]
		# Draw from either the null model or a distorted segregation ratio.
		ratio = random.choice(('9:3:3:1', '9:3:3:3'))
		observed = chisquarelib.create_observed_progeny(N=sum(expected), ratio=ratio)
		if min(observed) <= 0 or any(abs(observed[i] - expected[i]) < 2 for i in (0, 3)):
			continue
		statistic = sum((obs - exp) ** 2 / exp for obs, exp in zip(observed, expected))
		if all(abs(statistic - cutoff) > 0.02 for cutoff in cutoffs):
			return observed, expected
	raise ValueError('Could not draw a chi-square exercise with distinct table lookups')


#============================================
def setup_tables(observed: list, expected: list) -> str:
	"""Keep the offspring worksheet and critical values side by side."""
	rows = [[label, exp, obs, '__', '__']
		for label, exp, obs in zip(chisquarelib.PEA_PHENOTYPES, expected, observed)]
	worksheet = chisquarelib.render_table(
		chisquarelib.CALCULATION_HEADERS, rows, footer=(sum(observed), '__'))
	p_values = tuple(reversed(P_CUTOFFS))
	headers = ['df', *(f'{p:.2f}' for p in p_values)]
	critical_rows = [[df, *(f'{chisquarelib.get_critical_value(p, df):.2f}' for p in p_values)]
		for df in range(1, 5)]
	reference = chisquarelib.render_table(headers, critical_rows, 'Critical values: right-tail p',
		color='#606060')
	return ('<p>You cross two double heterozygous pea plants (YyRr &times; YyRr). '
		'Yellow seeds and round seeds are dominant. Test independent assortment at '
		'the 0.05 significance level.</p>'
		'<table role="presentation"><tr><td style="vertical-align: top; padding-right: 16px;">'
		+ worksheet + '</td><td style="vertical-align: top;">' + reference + '</td></tr></table>')


#============================================
def make_questions(observed: list, expected: list) -> list:
	"""Generate the sequence from the null hypothesis to the conclusion."""
	setup = setup_tables(observed, expected)
	null = 'The offspring proportions follow a 9:3:3:1 ratio.'
	choices = [null, 'The offspring proportions follow a 1:1:1:1 ratio.',
		'The offspring proportions follow a 3:1 ratio.',
		'The offspring proportions differ from 9:3:3:1.']
	random.shuffle(choices)
	parts = [(setup + '<p>What is the null hypothesis for this test?</p>', choices, null)]

	# Correct method, then use observed as divisor, omit the square, or reverse
	# the subtraction without squaring. Each method gives an evaluated sum.
	methods = ((True, True, False), (True, False, False),
		(False, True, False), (False, False, False), (False, False, True))
	contributions = []
	expressions = []
	for square, expected_divisor, reverse in methods:
		values = []
		row_choices = []
		for obs, exp in zip(observed, expected):
			first, second = (exp, obs) if reverse else (obs, exp)
			divisor = exp if expected_divisor else obs
			superscript = '<sup>2</sup>' if square else ''
			numerator = (first - second) ** 2 if square else first - second
			value = numerator / divisor
			values.append(value)
			row_choices.append(f'({first} &minus; {second}){superscript} &divide; {divisor} = {value:.3f}')
		contributions.append(values)
		expressions.append(row_choices)
	for index, phenotype in ((0, 'yellow, round'), (3, 'green, wrinkled')):
		choices = [row[index] for row in expressions]
		answer = choices[0]
		random.shuffle(choices)
		parts.append((f'<p>Which calculation gives the contribution of the {phenotype} '
			'row to &chi;<sup>2</sup>?</p>', choices, answer))

	totals = [sum(row) for row in contributions]
	choices = []
	for total, row in zip(totals, contributions):
		terms = ' + '.join(f'({value:.3f})' if value < 0 else f'{value:.3f}' for value in row)
		choices.append(f'{terms} &asymp; {total:.3f}'.replace('-', '&minus;'))
	answer = choices[0]
	random.shuffle(choices)
	parts.append(('<p>Which sum gives the total chi-square statistic?</p>', choices, answer))
	parts.append(('<p>How many degrees of freedom does the test have?</p>',
		['1', '2', '3', '4', str(sum(observed) - 1)], '3'))
	choices = [f'{chisquarelib.get_critical_value(ALPHA, df):.2f}' for df in range(1, 5)]
	parts.append(('<p>What is the critical value at the 0.05 significance level?</p>',
		choices, choices[2]))
	p_value = chisquarelib.get_p_value(totals[0], 3)
	ranges = ['p < 0.01', '0.01 &le; p < 0.05', '0.05 &le; p < 0.10',
		'0.10 &le; p < 0.50', '0.50 &le; p &le; 1.00']
	ranges = [label.replace('<', '&lt;') for label in ranges]
	range_index = sum(p_value >= cutoff for cutoff in P_CUTOFFS)
	parts.append(('<p>Which range contains the p-value?</p>', ranges, ranges[range_index]))
	decisions = ['Reject the null hypothesis. The deviation from 9:3:3:1 is significant.',
		'Reject the null hypothesis. The deviation from 9:3:3:1 is not significant.',
		'Fail to reject the null hypothesis. The deviation from 9:3:3:1 is significant.',
		'Fail to reject the null hypothesis. The deviation from 9:3:3:1 is not significant.']
	answer = decisions[0 if p_value < ALPHA else 3]
	random.shuffle(decisions)
	parts.append(('<p>What do you conclude at the 0.05 significance level?</p>', decisions, answer))
	return [bptools.formatBB_MC_Question(number, stem, choices, answer)
		for number, (stem, choices, answer) in enumerate(parts, 1)]


#============================================
def main() -> None:
	parser = bptools.make_arg_parser(description=__doc__)
	parser.set_defaults(duplicates=8)
	args = parser.parse_args()
	items = make_questions(*draw_counts())

	def write_question(number: int, _args: object) -> object | None:
		return items[number - 1] if number <= len(items) else None

	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile('MC'))


if __name__ == '__main__':
	main()
