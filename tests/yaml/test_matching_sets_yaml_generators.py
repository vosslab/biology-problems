
import random
import re

import bptools
from lib_test_utils import import_from_repo_path


def test_yaml_make_match_sets_permuteMatchingPairs_exclude_pairs_and_replacements(monkeypatch):
	mod = import_from_repo_path("matching_sets/yaml_match_to_bbq.py")

	def fake_format(N, question_text, answers_list, matching_list):
		return f"MAT\t{N}\t{question_text}\t{answers_list}\t{matching_list}\n"

	monkeypatch.setattr(bptools, "formatBB_YMATCH_Question", fake_format)
	random.seed(0)

	yaml_data = {
		"matching pairs": {
			"A": "alpha",
			"B": "beta",
			"C": "gamma",
		},
		"keys description": "letters",
		"key description": "letter",
		"values description": "words",
		"value description": "word",
		"items to match per question": 2,
		"exclude pairs": [("A", "B")],
		"replacement_rules": {
			"alpha": "ALPHA",
		},
	}

	questions = mod.permuteMatchingPairs(yaml_data, num_choices=2, max_questions=1)
	assert len(questions) == 2
	for q in questions:
		assert q.startswith("MAT\t")
		assert "'A', 'B'" not in q
		if "['A'" in q or ", 'A'" in q:
			assert "<strong>ALPHA</strong>" in q
			assert "alpha" not in q
	# If "A" is not sampled in this seed/run, replacement text may not appear at all.
	assert all("alpha" not in q for q in questions)


def test_yaml_matching_uses_values_as_prompts_and_colors_key_choices():
	module = import_from_repo_path('matching_sets/yaml_match_to_bbq.py')
	bank = {
		'keys description': 'titles',
		'key description': 'title',
		'values description': 'clues',
		'value description': 'clue',
		'matching pairs': {'Movie A': ['First clue'], 'Movie B': ['<em>Second clue</em>']},
	}
	item = module.permuteMatchingPairs(bank, num_choices=2)[0]
	assert 'For each numbered clue, select the matching title.' in item.question_text
	assert set(item.prompts_list) == {'First clue', '<em>Second clue</em>'}
	assert all('color:' in choice for choice in item.choices_list)
	assert {prompt: re.sub(r'<[^>]+>', '', choice)
		for prompt, choice in zip(item.prompts_list, item.choices_list, strict=True)} == {
			'First clue': 'Movie A', '<em>Second clue</em>': 'Movie B',
		}


def test_yaml_make_which_one_multiple_choice_makeQuestions2_nonflip_and_flip(monkeypatch):
	mod = import_from_repo_path("matching_sets/yaml_which_one_mc_to_bbq.py")

	def fake_format(N, question_text, choices_list, answer_text):
		return f"MC\t{N}\t{answer_text}\t{choices_list}\t{question_text}\n"

	monkeypatch.setattr(bptools, "formatBB_MC_Question", fake_format)
	random.seed(0)

	yaml_data = {
		"matching pairs": {
			"GeneA": ["Trait1", "Trait2"],
			"GeneB": ["Trait3"],
			"GeneC": ["Trait4"],
		},
		"keys description": "genes",
		"key description": "gene",
		"values description": "traits",
		"value description": "trait",
		"items to match per question": 2,
		"exclude pairs": [("GeneA", "GeneB")],
		"replacement_rules": {
			"Trait1": "TRAIT1",
		},
	}

	qs = mod.makeQuestions2(yaml_data, num_choices=2, flip=False)
	assert len(qs) == 2
	for q in qs:
		assert q.startswith("MC\t")
		# answer is a key when not flipped
		assert "\tGene" in q
		# choices include keys, not values
		assert "GeneA" in q or "GeneB" in q or "GeneC" in q

	# When the answer is GeneA (excluded with GeneB), ensure GeneB isn't in its choices.
	for q in qs:
		if "\tGeneA\t" in q:
			assert "GeneB" not in q

	qs_flip = mod.makeQuestions2(yaml_data, num_choices=2, flip=True)
	assert len(qs_flip) == 2
	for q in qs_flip:
		assert q.startswith("MC\t")
		# answer is a value when flipped
		assert any(trait in q for trait in ("Trait1", "Trait2", "Trait3", "Trait4"))

	# Replacement rules should be applied when the source token appears.
	for q in qs_flip:
		if "Trait1" in q:
			assert "<strong>TRAIT1</strong>" in q


def test_womc_distractor_only_and_null_exclude_pairs(monkeypatch):
	mod = import_from_repo_path("matching_sets/yaml_which_one_mc_to_bbq.py")

	def fake_format(N, question_text, choices_list, answer_text):
		return f"MC\t{N}\t{answer_text}\t{choices_list}\t{question_text}\n"

	monkeypatch.setattr(bptools, "formatBB_MC_Question", fake_format)
	random.seed(1)

	yaml_data = {
		"matching pairs": {
			"in silico": ["performed via computer simulation"],
			"in situ": ["in its original place"],
		},
		"keys description": "Latin phrases",
		"key description": "Latin phrase",
		"values description": "meanings",
		"value description": "meaning",
		"items to match per question": 3,
		"exclude pairs": None,
		"distractor only": ["in simulo"],
	}

	questions = mod.makeQuestions2(yaml_data, num_choices=3, flip=False)
	assert len(questions) == 2
	for question in questions:
		assert "in simulo" in question
		assert question.split("\t")[2] in ("in silico", "in situ")

	flipped = mod.makeQuestions2(yaml_data, num_choices=2, flip=True)
	assert len(flipped) == 2
	for question in flipped:
		assert "in simulo" not in question
