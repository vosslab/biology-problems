import re
import sys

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


def test_inversion_prompt_modes_share_all_distractors_and_key_the_correct_stage(monkeypatch) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	for flags, types in (([], {'para', 'peri'}), (['--para-only'], {'para'}),
			(['--peri-only'], {'peri'})):
		monkeypatch.setattr(sys, 'argv', [SCRIPT, *flags])
		args = module.parse_arguments()
		seen = set()
		for number in range(1, args.duplicates + 1):
			item = module.write_question(number, args)
			parents = re.findall(r'aria-label="([^"]+)"', item.question_text)
			assert [parent.count('breakpoint') for parent in parents] == [0, 2]
			interval = parents[1].split('breakpoint')[1]
			inversion = 'peri' if 'centromere' in interval else 'para'
			target = 'gametes' if 'reach a gamete' in item.question_text else 'recombinants'
			seen.add((inversion, target))
			assert len(set(item.choices_list)) == 8
			assert '<img' not in item.question_text + ''.join(item.choices_list)
			choices = [re.search(r'aria-label="([^"]+)"', choice).group(1)
				for choice in item.choices_list]
			keys = [re.search(r'aria-label="([^"]+)"', choice).group(1)
				for choice in item.answers_list]
			assert len(set(choices)) == 8
			assert any(choice.count('centromere') == 2 for choice in choices)
			assert sorted(choice.count('breakpoint') for choice in choices) == [0, 1, 2, 2, 2, 2, 2, 2]
			parent_keys = set(parents)
			if target == 'gametes':
				assert parent_keys.issubset(keys)
				assert len(keys) == (4 if inversion == 'peri' else 2)
				assert all(key.count('centromere') == 1 for key in keys)
			else:
				assert parent_keys.isdisjoint(keys)
				expected = [1, 1] if inversion == 'peri' else [0, 2]
				assert sorted(key.count('centromere') for key in keys) == expected
		assert seen == {(kind, target) for kind in types for target in ('gametes', 'recombinants')}
