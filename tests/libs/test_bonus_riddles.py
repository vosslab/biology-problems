"""Keep riddle verse and accepted answers while hiding instructor metadata."""

import argparse

import lib_test_utils


def test_bank_preserves_verse_and_answers_without_exposing_notes(
		tmp_path: object, monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path('problems/bonus-problems/riddles.py')
	bank = tmp_path / 'riddles.yml'
	bank.write_text('riddles:\n'
		'  - question: |-\n'
		'      First <clue>,\n'
		'      Second & clue?\n'
		'    answers: [solution, another solution]\n'
		'    source: Private attribution\n'
		'    notes: Private grading note\n')
	monkeypatch.setattr(module, 'BANK_FILE', bank)
	item = module.write_question(1, argparse.Namespace())
	assert 'First &lt;clue&gt;,<br/>Second &amp; clue?' in item.question_text
	assert item.answers_list == ['solution', 'another solution']
	assert 'Private' not in item.question_text
