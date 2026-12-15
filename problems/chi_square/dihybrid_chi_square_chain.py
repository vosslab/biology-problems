#!/usr/bin/env python3
"""Test a dihybrid ratio using one draw of pea seed counts."""

import random

import bptools
from bpq_chains.writer import QuestionChain, collect_and_write_chains, make_chain_parser
import chisquarelib


ALPHA = 0.05
WEIGHTS = (9, 3, 3, 1)
DF = len(WEIGHTS) - 1
REFERENCE_DF = (1, 2, 3, 4, 5)
P_CUTOFFS = (0.01, ALPHA, 0.10, 0.50)
ROW_QUESTIONS = ((0, 'yellow round'), (3, 'green wrinkled'))
DECIMAL_PLACES = 2


#============================================
def row_calculations(observed: int, expected: int, sample_size: int) -> tuple:
	"""Return the row contribution and formula followed by common calculation errors."""
	difference = observed - expected
	squared = difference ** 2
	subtraction = bptools.colorHTMLText(f'{observed:,} &minus; {expected:,}', '666666')
	square_expression = f'({subtraction})<sup><strong>2</strong></sup>'
	abs_expression = f'<strong>|</strong>{subtraction}<strong>|</strong>'
	return (
		(squared / expected, f'{square_expression} &divide; <strong>{expected:,}</strong>'),
		# Divide by the observed count.
		(squared / observed, f'{square_expression} &divide; <strong>{observed:,}</strong>'),
		# Use the absolute difference instead of squaring.
		(abs(difference) / expected, f'{abs_expression} &divide; <strong>{expected:,}</strong>'),
		# Omit the denominator.
		(squared, square_expression),
		# Divide by the whole sample size.
		(squared / sample_size, f'{square_expression} &divide; <strong>{sample_size:,}</strong>'),
	)


#============================================
def sum_terms(terms: list[float], divisor: int = 1) -> tuple[float, str]:
	"""Show rounded row terms while calculating from full precision."""
	expression = ' + '.join(f'{term:.{DECIMAL_PLACES}f}' for term in terms)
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
		if any(len({f'{value:.{DECIMAL_PLACES}f}' for value, _ in options}) != len(options)
				for options in question_options):
			continue
		# Keep rounded totals on the same side of each printed critical value.
		statistic = total_options[0][0]
		if all(abs(statistic - critical) > 0.01 for critical in critical_values):
			return observed, expected, row_options, total_options
	raise ValueError('Could not draw a chi-square exercise with distinct displayed answers')


#============================================
def setup_tables(observed: list, expected: list, statistic: float | None = None) -> str:
	"""Pair the counts and the right-tail lookup table in one shared setup."""
	rows = [[phenotype, exp, obs, '__', '__']
		for phenotype, exp, obs in zip(chisquarelib.PEA_PHENOTYPES, expected, observed)]
	footer_value = '__' if statistic is None else statistic
	worksheet = chisquarelib.render_table(chisquarelib.CALCULATION_HEADERS, rows,
		footer=(sum(observed), footer_value), footer_decimals=DECIMAL_PLACES)
	work = 'each contribution and the total' if statistic is None else 'the contribution'
	return ('<p>Two pea plants heterozygous for seed color and shape were crossed '
		'(YyRr &times; YyRr). Yellow seeds and round seeds are dominant. '
		'Use a chi-square goodness-of-fit test for independent assortment at '
		f'a {chisquarelib.SIGNIFICANCE_LABEL} of {ALPHA:.2f}. Round {work} '
		'to two decimal places.</p>' + chisquarelib.with_compact_reference(worksheet))


#============================================
def numeric_answers(calculations: tuple) -> tuple[list[str], str]:
	"""Show the work and order the choices by their results."""
	choices = {value: f'{expression} &asymp; {value:.{DECIMAL_PLACES}f}'
		for value, expression in calculations}
	return [choices[value] for value in sorted(choices)], choices[calculations[0][0]]


#============================================
def make_chain(short_exam: bool = False) -> QuestionChain:
	"""Build the eight-part quiz or the five-part exam from the same kind of draw."""
	observed, expected, row_options, total_options = draw_exercise()
	statistic = total_options[0][0]
	if short_exam:
		null_answer = 'The expected offspring phenotype ratio is 9:3:3:1 in the order shown in the table.'
		null_choices = [null_answer,
			# Directional alternatives for two phenotypes, as in the archived dihybrid exam.
			'The expected fraction of yellow round offspring is greater than 9/16.',
			'The expected fraction of green wrinkled offspring is less than 1/16.']
		random.shuffle(null_choices)
		row_questions = (random.choice(ROW_QUESTIONS),)
	else:
		# Testcross, reversed dominance, swapped categories, or a 2:1 ratio per trait.
		ratios = ('1:1:1:1', '1:3:3:9', '3:3:9:1', '4:2:2:1', '9:3:3:1')
		null_choices = [f'The offspring phenotype probabilities follow a <code>{ratio}</code> ratio.'
			for ratio in ratios]
		null_answer = null_choices[-1]
		row_questions = ROW_QUESTIONS
	questions = [(f'What is the {chisquarelib.NULL_HYPOTHESIS_LABEL}?', null_choices, null_answer)]
	for index, phenotype in row_questions:
		questions.append((f'Which calculation gives the chi-square contribution of the {phenotype} row?',
			*numeric_answers(row_options[index])))
	degrees = chisquarelib.DEGREES_OF_FREEDOM_LABEL
	critical_values = {df: chisquarelib.get_critical_value(ALPHA, df) for df in REFERENCE_DF}
	critical_value = critical_values[DF]
	critical = chisquarelib.CRITICAL_VALUE_LABEL
	null_hypothesis = chisquarelib.NULL_HYPOTHESIS_LABEL
	significance = chisquarelib.SIGNIFICANCE_LABEL
	if short_exam:
		pairs = (
			(1, critical_values[1]),
			(2, critical_values[2]),
			(DF, chisquarelib.get_critical_value(0.10, DF)),  # Read the neighboring alpha column.
			(DF, critical_value),
			(DF + 1, critical_value),  # Use the category count as df.
		)
		choices = {(df, value): f'<code>{df}</code> <i>and</i> <code>{value:.2f}</code>' for df, value in pairs}
		questions.append((f'How many {degrees} does the test have, and what is the {critical} '
			f'at a {significance} of {ALPHA:.2f}?', list(choices.values()), choices[(DF, critical_value)]))
	else:
		questions.append((f'Which sum gives the total {chisquarelib.STATISTIC_LABEL}? '
			'Choices show rounded terms. Totals use the unrounded values.', *numeric_answers(total_options)))
		degree_choices = [f'<code>{value}</code>' for value in (1, 2, 3, 4, sum(observed) - 1)]
		questions.append((f'How many {degrees} does the test have?', degree_choices, f'<code>{DF}</code>'))
		critical_choices = [f'<code>{value:.2f}</code>' for value in critical_values.values()]
		questions.append((f'What is the {critical} at a {significance} of {ALPHA:.2f}?',
			critical_choices, f'<code>{critical_value:.2f}</code>'))
	p_value = chisquarelib.get_p_value(statistic, DF)
	intervals = [f'<code>{interval}</code>' for interval in (
		'p &lt; 0.01',
		'0.01 &le; p &lt; 0.05',
		'0.05 &le; p &lt; 0.10',
		'0.10 &le; p &lt; 0.50',
		'0.50 &le; p &le; 1.00',
	)]
	interval_index = sum(p_value >= cutoff for cutoff in P_CUTOFFS)
	questions.append((f'Which interval contains the {chisquarelib.P_VALUE_LABEL}?',
		intervals, intervals[interval_index]))
	if short_exam:
		reject = bptools.colorHTMLText('<strong>REJECT</strong>', 'e60000')
		fail_to_reject = bptools.colorHTMLText('<strong>FAIL to REJECT</strong>', '008000')
		decisions = [
			f'The chi-square statistic (&chi;<sup>2</sup>) is {comparison} than the {critical}, '
			f'so we {action} the {null_hypothesis}.'
			for action in (reject, fail_to_reject)
			for comparison in ('greater', 'less')
		]
		decision = decisions[0 if statistic > critical_value else 3]
	else:
		decisions = [
			f'Reject the {null_hypothesis}. The departure is significant.',
			f'Reject the {null_hypothesis}. The departure is not significant.',
			f'Fail to reject the {null_hypothesis}. The departure is significant.',
			f'Fail to reject the {null_hypothesis}. The departure is not significant.',
			f'Fail to reject the {null_hypothesis}. The data prove the expected ratio.',
		]
		decision = decisions[0 if p_value < ALPHA else 3]
		random.shuffle(decisions)
	questions.append((f'What do you conclude at a {significance} of {ALPHA:.2f}?', decisions, decision))
	parts = [bptools.formatBB_MC_Question(number, f'<p>{stem}</p>', choices, key)
		for number, (stem, choices, key) in enumerate(questions, 1)]
	return QuestionChain(setup_tables(observed, expected, statistic if short_exam else None), parts)


#============================================
def main() -> None:
	parser = make_chain_parser(description=__doc__,
		short_exam_help='Generate the 5-question exam with a filled-in chi-square total (default: 8-question quiz).')
	args = parser.parse_args()
	collect_and_write_chains(lambda: make_chain(args.short_exam), args=args)


if __name__ == '__main__':
	main()
