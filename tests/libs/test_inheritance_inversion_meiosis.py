import argparse
import random

import lxml.html
import pytest

import lib_test_utils


SCRIPT = 'problems/inheritance-problems/chromosome_visuals/inversion_meiosis.py'


@pytest.mark.parametrize(('centromere_gap', 'expected', 'junctions'), [
	(2, ('AB|CDEFGHDC|BA', 'LKJIHGFEIJKL'), ((7, 9), (6, 8))),
	(10, ('ABCDEFGHDCBA', 'LK|JIHGFEIJ|KL'), ((6, 8), (7, 9))),
	(5, ('ABCDE|FGHDCBA', 'LKJIHGF|EIJKL'), ((7, 9), (6, 9))),
])
def test_reciprocal_products_preserve_marker_order_and_junctions(
		centromere_gap, expected, junctions) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	case = module.make_inversion('ABCDEFGHIJKL', 6, centromere_gap)
	products = tuple(''.join(marker or '|' for marker, _, _ in product.markers)
		for product in case.recombinants)
	assert products == expected
	assert tuple(product.junctions for product in case.recombinants) == junctions


def test_inversion_questions_key_the_two_direct_products(monkeypatch: pytest.MonkeyPatch) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module, 'random', random.Random(417))
	for inversion, centromeres, num_choices in (
		('para', [0, 2], 8), ('peri', [1, 1], 5),
	):
		args = argparse.Namespace(initial_cases=[inversion], num_choices=num_choices)
		item = module.write_question(1, args)
		stem = lxml.html.fragment_fromstring(item.question_text, create_parent=True)
		parent_labels = stem.xpath('.//table[@role="img"]/@aria-label')
		standard, inverted = [label.replace(' breakpoint', '').split() for label in parent_labels]
		standard_cut = standard.index('crossover')
		inverted_cut = inverted.index('crossover')
		assert (standard[standard_cut - 1], standard[standard_cut + 1]) == (
			inverted[inverted_cut - 1], inverted[inverted_cut + 1])
		genes = [token for token in standard if len(token) == 1]
		assert all(ord(right) == ord(left) + 1 for left, right in zip(genes, genes[1:]))
		regions = parent_labels[1].split('breakpoint')
		assert len(regions) == 3
		assert all(sum(len(token) == 1 for token in region.split()) >= 4 for region in regions)
		keys = [lxml.html.fromstring(answer).get('aria-label') for answer in item.answers_list]
		assert len(set(item.choices_list)) == num_choices
		assert sorted(key.split().count('centromere') for key in keys) == centromeres
		# Trace each reciprocal product through the X in the displayed orientation.
		expected = {
			' '.join(standard[:standard_cut] + inverted[inverted_cut + 1:]),
			' '.join(reversed(inverted[:inverted_cut] + standard[standard_cut + 1:])),
		}
		assert {key.replace(' breakpoint', '') for key in keys} == expected
