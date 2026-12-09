#!/usr/bin/env python3
"""Test a dihybrid ratio in eight steps using one draw of pea seed counts."""

import random

import bptools
from bpq_chains.writer import QuestionChain, collect_and_write_chains
import chisquarelib


ALPHA = 0.05
SIGNIFICANCE = bptools.colorHTMLText('level of significance (&alpha;)', 'a719db')
NULL_HYPOTHESIS = bptools.colorHTMLText('null hypothesis (H<sub>0</sub>)', '49358c')
WEIGHTS = (9, 3, 3, 1)
DF = len(WEIGHTS) - 1
REFERENCE_DF = (1, 2, 3, 4, 5)
P_CUTOFFS = (0.01, ALPHA, 0.10, 0.50)
ROW_QUESTIONS = ((0, 'yellow round'), (3, 'green wrinkled'))


#============================================
def row_calculations(observed: int, expected: int, sample_size: int) -> tuple:
	"""Return the row contribution and formula followed by common calculation errors."""
	difference = observed - expected
	squared = difference ** 2
	subtraction = f'{observed} &ndash; {expected}'
	square_expression = f'({subtraction})<sup>2</sup>'
	return (
		(squared / expected, f'{square_expression} &divide; {expected}'),
		# Divide by the observed count.
		(squared / observed, f'{square_expression} &divide; {observed}'),
		# Use the absolute difference instead of squaring.
		(abs(difference) / expected, f'|{subtraction}| &divide; {expected}'),
		# Omit the denominator.
		(squared, square_expression),
		# Divide by the whole sample size.
		(squared / sample_size, f'{square_expression} &divide; {sample_size}'),
	)


#============================================
def sum_terms(terms: list[float], divisor: int = 1) -> tuple[float, str]:
	"""Show rounded row terms while calculating from full precision."""
	expression = ' + '.join(f'{term:.3f}' for term in terms)
	if divisor != 1:
		expression = f'({expression}) &divide; {divisor}'
	return sum(terms) / divisor, expression


#============================================
def draw_exercise() -> tuple[list, list, list, tuple]:
	"""Keep draws with distinct displayed choices and unambiguous table lookups."""
	critical_values = [chisquarelib.get_critical_value(p, DF) for p in P_CUTOFFS]
	for _ in range(100):
		scale = random.randint(10, 20)
		expected = [scale * weight for weight in WEIGHTS]
		sample_size = sum(expected)
		ratio = random.choice(('9:3:3:1', '9:3:3:3'))
		observed = chisquarelib.create_observed_progeny(N=sample_size, ratio=ratio)
		if min(observed) <= 0 or sum(observed) != sample_size:
			continue
		row_options = [row_calculations(obs, exp, sample_size)
			for obs, exp in zip(observed, expected)]
		terms = [calculations[0][0] for calculations in row_options]
		partial_terms = terms.copy()
		partial_terms.remove(max(terms))
		total_options = (
			sum_terms(terms),
			sum_terms(partial_terms),  # Omit the largest contribution.
			sum_terms(terms, len(terms)),  # Average the contributions.
			sum_terms([calc[1][0] for calc in row_options]),  # Divide by observed counts.
			sum_terms(terms + [terms[3]]),  # Count the last category twice.
		)
		question_options = [row_options[index] for index, _ in ROW_QUESTIONS] + [total_options]
		if any(len({f'{value:.3f}' for value, _ in options}) != len(options)
				for options in question_options):
			continue
		# The critical values print to two decimals and answers to three.
		statistic = total_options[0][0]
		if all(abs(statistic - critical) > 0.01 for critical in critical_values):
			return observed, expected, row_options, total_options
	raise ValueError('Could not draw a chi-square exercise with distinct displayed answers')


#============================================
def setup_tables(observed: list, expected: list) -> str:
	"""Pair the counts and the right-tail lookup table in one shared setup."""
	rows = [[phenotype, exp, obs, '__', '__']
		for phenotype, exp, obs in zip(chisquarelib.PEA_PHENOTYPES, expected, observed)]
	worksheet = chisquarelib.render_table(chisquarelib.CALCULATION_HEADERS, rows,
		footer=(sum(observed), '__'))
	p_values = tuple(reversed(P_CUTOFFS))
	headers = ['df', *(f'{p:.2f}' for p in p_values)]
	rows = [[df, *(f'{chisquarelib.get_critical_value(p, df):.2f}' for p in p_values)]
		for df in REFERENCE_DF]
	reference = chisquarelib.render_table(headers, rows, 'Right-tail critical values',
		color='#003fff')
	return ('<p>Two pea plants heterozygous for seed color and shape were crossed '
		'(YyRr &times; YyRr). Yellow seeds and round seeds are dominant. '
		'Use a chi-square goodness-of-fit test for independent assortment at '
		f'a {SIGNIFICANCE} of {ALPHA:.2f}. Round each contribution and the total '
		'to three decimal places.</p>'
		'<table role="presentation"><tr><td style="vertical-align: top; padding-right: 16px;">'
		+ worksheet + '</td><td style="vertical-align: top;">' + reference + '</td></tr></table>')


#============================================
def numeric_answers(calculations: tuple) -> tuple[list[str], str]:
	"""Show the work and order the choices by their results."""
	choices = {value: f'{expression} &asymp; {value:.3f}' for value, expression in calculations}
	return [choices[value] for value in sorted(choices)], choices[calculations[0][0]]


#============================================
def make_chain() -> QuestionChain:
	"""Build one chain with eight independently keyed multiple-choice parts."""
	observed, expected, row_options, total_options = draw_exercise()
	# Testcross, reversed dominance, swapped categories, or a 2:1 ratio per trait.
	ratios = ('1:1:1:1', '1:3:3:9', '3:3:9:1', '4:2:2:1', '9:3:3:1')
	null_choices = [f'The offspring phenotype probabilities follow a {ratio} ratio.'
		for ratio in ratios]
	questions = [(f'What is the {NULL_HYPOTHESIS}?', null_choices, null_choices[-1])]
	for index, phenotype in ROW_QUESTIONS:
		questions.append((f'Which calculation gives the chi-square contribution of the {phenotype} row?',
			*numeric_answers(row_options[index])))
	statistic = bptools.colorHTMLText('chi-square statistic (&chi;<sup>2</sup>)', '00775f')
	questions.append((f'Which sum gives the total {statistic}? '
		'Choices show rounded terms. Totals use the unrounded values.',
		*numeric_answers(total_options)))
	degrees = bptools.colorHTMLText('degrees of freedom', '6c6c00')
	questions.append((f'How many {degrees} does the test have?',
		['1', '2', '3', '4', str(sum(observed) - 1)], str(DF)))
	critical_choices = [f'{chisquarelib.get_critical_value(ALPHA, df):.2f}' for df in REFERENCE_DF]
	critical = bptools.colorHTMLText('critical value', '003fff')
	questions.append((f'What is the {critical} at a {SIGNIFICANCE} of {ALPHA:.2f}?',
		critical_choices, critical_choices[REFERENCE_DF.index(DF)]))
	p_value = chisquarelib.get_p_value(total_options[0][0], DF)
	intervals = [
		'p &lt; 0.01',
		'0.01 &le; p &lt; 0.05',
		'0.05 &le; p &lt; 0.10',
		'0.10 &le; p &lt; 0.50',
		'0.50 &le; p &le; 1.00',
	]
	interval_index = sum(p_value >= cutoff for cutoff in P_CUTOFFS)
	p_value_label = bptools.colorHTMLText('p-value', 'c80085')
	questions.append((f'Which interval contains the {p_value_label}?', intervals, intervals[interval_index]))
	decisions = [
		f'Reject the {NULL_HYPOTHESIS}. The departure is significant.',
		f'Reject the {NULL_HYPOTHESIS}. The departure is not significant.',
		f'Fail to reject the {NULL_HYPOTHESIS}. The departure is significant.',
		f'Fail to reject the {NULL_HYPOTHESIS}. The departure is not significant.',
		f'Fail to reject the {NULL_HYPOTHESIS}. The data prove the expected ratio.',
	]
	decision = decisions[0 if p_value < ALPHA else 3]
	random.shuffle(decisions)
	questions.append((f'What do you conclude at a {SIGNIFICANCE} of {ALPHA:.2f}?', decisions, decision))
	parts = [bptools.formatBB_MC_Question(number, f'<p>{stem}</p>', choices, key)
		for number, (stem, choices, key) in enumerate(questions, 1)]
	return QuestionChain(setup_tables(observed, expected), parts)


#============================================
def main() -> None:
	collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
