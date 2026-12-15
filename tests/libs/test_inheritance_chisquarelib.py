
import random
import re
from html import unescape

import lxml.html
import pytest

import bptools
from lib_test_utils import import_from_repo_path
from lib_test_utils import repo_abs_path


def test_chi_square_term_colors_match_the_hypothesis_testing_banks():
	chisquarelib = import_from_repo_path('problems/chi_square/chisquarelib.py')
	labels = {
		'nullhyp': chisquarelib.NULL_HYPOTHESIS_LABEL,
		'althyp': chisquarelib.ALTERNATIVE_HYPOTHESIS_LABEL,
		'losa': chisquarelib.SIGNIFICANCE_LABEL,
		'critval': chisquarelib.CRITICAL_VALUE_LABEL,
		'p-value': chisquarelib.P_VALUE_LABEL,
	}
	banks = {
		'problems/matching_sets/biostatistics/hypothesis_testing_terms.yml': {
			'dof': chisquarelib.DEGREES_OF_FREEDOM_LABEL, 'teststat': chisquarelib.STATISTIC_LABEL,
		},
		'problems/matching_sets/biostatistics/chi-square_terms.yml': {
			'dof': chisquarelib.DEGREES_OF_FREEDOM_LABEL, 'c2s': chisquarelib.STATISTIC_LABEL,
		},
		'problems/multiple_choice_statements/biostatistics/hypothesis_testing_decisions.yml': {
			'teststat': chisquarelib.STATISTIC_LABEL,
		},
	}
	color = re.compile(r'\bcolor:\s*(#[0-9a-f]{6})\b', re.IGNORECASE)
	for bank, extra_labels in banks.items():
		replacements = bptools.readYamlFile(repo_abs_path(bank))['replacement_rules']
		for key, label in (labels | extra_labels).items():
			assert color.search(label)[1].lower() == color.search(replacements[key])[1].lower(), (bank, key)


def test_chisquarelib_probability_helpers():
	chisquarelib = import_from_repo_path("problems/chi_square/chisquarelib.py")
	p_value = chisquarelib.get_p_value(7.81472790325, 3)
	assert abs(p_value - 0.05) < 1e-9
	critical = chisquarelib.get_critical_value(0.05, 3)
	assert abs(critical - 7.81472790325) < 1e-9


def test_chisquarelib_create_observed_progeny_is_deterministic_with_seed():
	chisquarelib = import_from_repo_path("problems/chi_square/chisquarelib.py")
	random.seed(0)
	counts = chisquarelib.create_observed_progeny(20, "9:2:4:1")
	assert isinstance(counts, list)
	assert len(counts) == 4
	assert sum(counts) == 20


def test_supplied_tables_preserve_wrong_work_for_any_category_count():
	chisquarelib = import_from_repo_path("problems/chi_square/chisquarelib.py")
	for count in (2, 3, 6):
		labels = [f"Biological category {index}" for index in range(count)]
		# The omitted square and incorrect total are intentional student errors.
		rows = [[10, 12, "(12 - 10) / 10", "0.200"] for _ in labels]
		text = chisquarelib.create_data_table(rows + ["999.000"], labels=labels)
		assert all(label in text for label in labels)
		assert text.count('(12 - 10) / 10') == count
		assert '999.000' in text
		assert 'Yellow' not in text


def test_worked_tables_sum_exact_contributions_before_rounding():
	chisquarelib = import_from_repo_path("problems/chi_square/chisquarelib.py")
	text = chisquarelib.create_worked_table(
		["One", "Two", "Three", "Four", "Five", "Six"],
		[2, 4, 8, 9, 3, 10], [6] * 6)
	# Rounded row contributions add to 9.668, but the exact total rounds to 9.667.
	assert '16 / 6' in text
	assert '&chi;<sup>2</sup> = 9.667' in text
	assert 'scope="col"' in text and 'scope="row"' in text

	# Fractional expected counts need grouping in the displayed division as well.
	text = chisquarelib.create_worked_table(["Purple", "White"], [1, 2], [1.5, 1.5])
	assert '(1/4) / (3/2)' in text
	assert '&chi;<sup>2</sup> = 0.333' in text


def test_reference_table_supports_requested_degrees_and_tail_probability():
	chisquarelib = import_from_repo_path("problems/chi_square/chisquarelib.py")
	text = chisquarelib.make_chi_square_table(degrees_of_freedom=(5,), p_values=(0.05,))
	assert '11.07' in text
	assert '0.05' in text
	assert 'probability in the right tail' in text


@pytest.mark.parametrize(('observed', 'answer_index'), [([101, 23, 24, 12], 3), ([65, 42, 37, 16], 0)])
def test_dihybrid_short_exam_uses_the_prefilled_statistic_for_its_conclusion(monkeypatch, observed, answer_index):
	generator = import_from_repo_path('problems/chi_square/dihybrid_chi_square_chain.py')
	expected = [90, 30, 30, 10]
	rows = [generator.row_calculations(obs, exp, sum(observed))
		for obs, exp in zip(observed, expected, strict=True)]
	total = sum((obs - exp) ** 2 / exp for obs, exp in zip(observed, expected, strict=True))
	monkeypatch.setattr(generator, 'draw_exercise', lambda: (observed, expected, rows, ((total, 'sum'),)))
	chain = generator.make_chain(short_exam=True)
	assert len(chain.parts) == 5
	assert len(chain.parts[0].choices_list) == 3
	assert chain.parts[0].answer_text == (
		'The expected offspring phenotype ratio is 9:3:3:1 in the order shown in the table.')
	worksheet = lxml.html.fragment_fromstring(chain.setup_html, create_parent=True)
	assert worksheet.xpath('.//tfoot/tr/td[last()]')[0].text_content() == unescape(f'&chi;2 = {total:.2f}')
	assert chain.parts[2].answer_text == '<code>3</code> <i>and</i> <code>7.81</code>'
	conclusion = chain.parts[-1]
	choices = [lxml.html.fragment_fromstring(choice, create_parent=True)
		for choice in conclusion.choices_list]
	prefix = 'The chi-square statistic (&chi;2) is '
	expected_labels = [
		f'{prefix}greater than the critical value, so we REJECT the null hypothesis (H0).',
		f'{prefix}less than the critical value, so we REJECT the null hypothesis (H0).',
		f'{prefix}greater than the critical value, so we FAIL to REJECT the null hypothesis (H0).',
		f'{prefix}less than the critical value, so we FAIL to REJECT the null hypothesis (H0).',
	]
	assert [choice.text_content() for choice in choices] == [unescape(label) for label in expected_labels]
	actions = [choice.xpath('.//span[strong]/@style') for choice in choices]
	assert actions == [['color: #e60000;']] * 2 + [['color: #008000;']] * 2
	for choice in choices:
		terms = {span.text_content(): span.get('style') for span in choice.xpath('.//span[not(strong)]')}
		assert terms == {'critical value': 'color: #003fff;', 'null hypothesis (H0)': 'color: #460a5c;'}
	assert conclusion.answer_index == answer_index
