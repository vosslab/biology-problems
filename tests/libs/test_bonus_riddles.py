"""Keep riddle verse and accepted answers while hiding instructor metadata."""

import argparse
import base64
import re
import xml.etree.ElementTree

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
	encoded = re.search(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)', item.question_text)[1]
	root, elements = xml.etree.ElementTree.XMLID(base64.b64decode(encoded))
	assert [label.text for label in elements['riddle-text']] == ['First <clue>,', 'Second & clue?']
	assert 'First <clue>,\nSecond & clue?' in elements['train-description'].text
	assert 'First &lt;clue&gt;,' in item.question_text
	identifiers = [element.get('id') for element in root.iter() if element.get('id')]
	assert len(identifiers) == len(set(identifiers))
	assert set(root.get('aria-labelledby').split()).issubset(identifiers)
	assert item.answers_list == ['solution', 'another solution']
	assert 'Private' not in item.question_text


def test_long_riddle_grows_the_bubble_instead_of_clipping() -> None:
	module = lib_test_utils.import_from_repo_path('problems/bonus-problems/riddles.py')
	question = 'A longer verse needs space for every word. ' * 18
	root, elements = xml.etree.ElementTree.XMLID(module.render_riddle_svg(question))
	height = float(root.get('height').removesuffix('px'))
	template = xml.etree.ElementTree.parse(module.ART_FILE).getroot()
	assert height > float(template.get('height').removesuffix('px'))
	assert all(0 < float(label.get('y')) < height for label in elements['riddle-text'])
	assert elements['train-description'].text.endswith(question)
	assert float(elements['background'].get('height')) == height
