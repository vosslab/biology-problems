"""Permanent contract: distinct assessment items, valid answer choices, finite consumption."""

# Standard Library
import os
import sys
import random
import argparse
import itertools
import subprocess
from fractions import Fraction
from pathlib import Path

# Pip Modules
import lxml.html
import pytest
import qti_package_maker.package_interface

# Local Repo Modules
import file_utils
import lib_test_utils


@pytest.mark.parametrize("filename", [
	"lethal_allele_survival.py",
	"monohybrid_litter_inference.py",
])
def test_scenario_pool_has_unique_stems_and_stops_at_exhaustion(
		filename: str, monkeypatch: pytest.MonkeyPatch) -> None:
	"""Answer shuffling must never disguise a repeated question setup."""
	module = lib_test_utils.import_from_repo_path(f"problems/inheritance-problems/{filename}")
	monkeypatch.setattr(module, "random", random.Random(31415))
	module.SCENARIOS = module.build_scenarios()
	module.random.shuffle(module.SCENARIOS)
	items = [module.write_question(n, argparse.Namespace())
		for n in range(1, len(module.SCENARIOS) + 1)]
	stems = [item.question_text for item in items]
	assert len(stems) > 0
	assert len(stems) == len(set(stems))
	assert module.write_question(len(items) + 1, argparse.Namespace()) is None
	assert all(item.choices_list.count(item.answer_text) == 1 for item in items)


def test_two_trait_scenarios_require_both_traits_and_match_gamete_counts():
	"""Exclude fixed-trait crosses and verify every retained key independently."""
	module = lib_test_utils.import_from_repo_path(
		"problems/inheritance-problems/dominant_and_X-linked_recessive_variations.py")
	expected = set()
	event_targets = {
		'both': (True, True), 'only_ad': (True, False),
		'only_xlr': (False, True), 'neither': (False, False),
	}
	for ad, xlr, group in itertools.product(
		module.AD_GENOTYPE_CHOICES, module.XLR_GENOTYPE_CHOICES, module.GROUP_TYPES,
	):
		# Enumerate equiprobable gametes, retaining duplicates from homozygotes.
		father_x = (xlr[0][:-1], 'Y')
		mother_x = (xlr[1][:2], xlr[1][2:])
		outcomes = []
		for dad_a, mom_a, dad_x, mom_x in itertools.product(ad[0], ad[1], father_x, mother_x):
			if group == 'sons' and dad_x != 'Y':
				continue
			if group == 'daughters' and dad_x == 'Y':
				continue
			ad_affected = 'A' in (dad_a, mom_a)
			xlr_affected = mom_x == 'Xa' and dad_x in ('Y', 'Xa')
			outcomes.append((ad_affected, xlr_affected))
		# Both phenotypes must be possible at each locus within the requested group.
		if any(len({outcome[locus] for outcome in outcomes}) < 2 for locus in (0, 1)):
			continue
		for event, target in event_targets.items():
			probability = Fraction(outcomes.count(target), len(outcomes))
			if probability in module.ALLOWED_ANSWERS:
				expected.add((ad, xlr, event, group, probability))
	pools = module.scenarios_by_answer()
	actual = {scenario for scenarios in pools.values() for scenario in scenarios}
	assert actual == expected
	assert len(pools) > 1
	assert all(scenarios and all(s[-1] == probability for s in scenarios)
		for probability, scenarios in pools.items())


def test_two_trait_question_names_parents_in_family_clues(monkeypatch):
	module = lib_test_utils.import_from_repo_path(
		"problems/inheritance-problems/dominant_and_X-linked_recessive_variations.py")
	monkeypatch.setattr(module.bptools, 'choose_student_names', lambda count: ['Adam', 'Nicole'])
	monkeypatch.setattr(module, 'generate_scenario',
		lambda: (('Aa', 'Aa'), ('XAY', 'XAXa'), 'only_xlr', 'sons', Fraction(1, 8)))
	monkeypatch.setattr(module, 'random', random.Random(0))
	item = module.write_question(1, argparse.Namespace())
	document = lxml.html.fragment_fromstring(item.question_text, create_parent=True)
	assert document.xpath('.//span[@style="color: #076dad;"]/text()') == ['Adam (\u2642)', 'sons']
	assert document.xpath('.//span[@style="color: #cc0066;"]/text()') == ['Nicole (\u2640)']
	stem = document.text_content()
	assert "Nicole's father has" in stem
	assert "Nicole's mother has" in stem
	paragraphs = document.xpath('./p')
	assert all('The disorder affects' in paragraph.text_content() for paragraph in paragraphs[:2])
	assert document.xpath('./p/em')[0].text_content().startswith('Reminder: ')
	assert item.answer_text == '1/8, 12.5%'


def test_two_trait_generator_runs_with_only_repo_and_qti_import_roots(tmp_path: Path) -> None:
	"""Exercise the standalone subprocess environment used by exam export."""
	root = Path(file_utils.get_repo_root())
	qti_root = Path(qti_package_maker.package_interface.__file__).resolve().parents[1]
	script = root / 'problems/inheritance-problems/dominant_and_X-linked_recessive_variations.py'
	env = {**os.environ, 'PYTHONPATH': os.pathsep.join(map(str, (root, qti_root)))}
	result = subprocess.run([sys.executable, str(script), '-d', '1', '-x', '1'],
		cwd=tmp_path, env=env, capture_output=True, text=True)
	assert result.returncode == 0, result.stderr
	output, = tmp_path.glob('bbq-*.txt')
	assert output.read_text().startswith('MC\t')


@pytest.mark.parametrize("female, male, daughter_fraction", [
	("orange", "orange", Fraction(0)),
	("orange", "black", Fraction(1)),
	("black", "orange", Fraction(1)),
	("black", "black", Fraction(0)),
	("tortoiseshell", "orange", Fraction(1, 2)),
	("tortoiseshell", "black", Fraction(1, 2)),
])
def test_tortoiseshell_daughter_and_all_offspring_denominators(
		female, male, daughter_fraction, monkeypatch):
	"""Daughter questions must select female kittens instead of an empty group."""
	module = lib_test_utils.import_from_repo_path(
		"problems/inheritance-problems/x_linked_tortoiseshell.py")
	monkeypatch.setattr(module, "random", random.Random(31415))
	# Daughters inherit their father's color allele. No sons are tortoiseshell
	# in these XX/XY crosses, so the fraction among all kittens is halved.
	for group, expected in (("daughters", daughter_fraction), ("offspring", daughter_fraction / 2)):
		draws = iter((female, male, group))
		monkeypatch.setattr(module.random, "choice", lambda options: next(draws))
		assert module.make_cross() == (female, male, group, expected)
