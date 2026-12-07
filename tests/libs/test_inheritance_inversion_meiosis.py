import argparse
import random

import lxml.html
import pytest

import lib_test_utils


SCRIPT = 'problems/inheritance-problems/chromosome_visuals/inversion_meiosis.py'


@pytest.mark.parametrize(('centromere_gap', 'expected', 'junctions'), [
	(1, ('A|BCDEB|A', 'GFEDCFG'), ((4, 6), (4, 5))),
	(6, ('ABCDEBA', 'G|FEDCF|G'), ((3, 5), (5, 6))),
	(4, ('ABCD|EBA', 'GFE|DCFG'), ((3, 6), (5, 6))),
])
def test_reciprocal_products_preserve_marker_order_and_junctions(
		centromere_gap, expected, junctions) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	case = module.make_inversion('ABCDEFG', 3, centromere_gap)
	products = tuple(''.join(marker or '|' for marker, _, _ in product.markers)
		for product in case.recombinants)
	assert products == expected
	assert tuple(product.junctions for product in case.recombinants) == junctions


def test_inversion_questions_key_products_for_the_requested_stage(monkeypatch: pytest.MonkeyPatch) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module, 'random', random.Random(417))
	monkeypatch.setattr(module.bptools, 'generate_gene_letters', lambda size, clear: 'ABCDEFGH'[:size])
	for inversion, stage, centromeres in (
		('para', 'gametes', [1, 1]), ('peri', 'gametes', [1, 1, 1, 1]), ('para', 'recombinants', [0, 2]),
	):
		args = argparse.Namespace(initial_cases=[(inversion, stage)])
		item = module.write_question(1, args)
		stem = lxml.html.fragment_fromstring(item.question_text, create_parent=True)
		parents = set(stem.xpath('.//table[@role="img"]/@aria-label'))
		keys = [lxml.html.fromstring(answer).get('aria-label') for answer in item.answers_list]
		assert len(parents) == 2
		assert sorted(key.split().count('centromere') for key in keys) == centromeres
		assert set(keys) & parents == (parents if stage == 'gametes' else set())
