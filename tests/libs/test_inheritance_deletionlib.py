import importlib
import random
import sys

import lxml.html
import pytest

import lib_test_utils


def load_deletionlib():
	visuals_dir = lib_test_utils.repo_abs_path('problems/inheritance-problems/chromosome_visuals')
	with lib_test_utils.temp_sys_path(visuals_dir):
		return importlib.import_module('chromosome_lib.deletionlib')


def test_deletion_diagram_preserves_coverage_and_color_meaning() -> None:
	deletionlib = load_deletionlib()
	gene_order = list("FADBEC")
	deletions = [list("ADF"), list("BDE"), list("CE")]
	colors = {"ADF": "843b62", "BDE": "006d77", "CE": "5a3e85"}
	markup = deletionlib.make_html_table(gene_order, deletions, colors)
	fragment = lxml.html.fragment_fromstring(markup, create_parent="div")
	rows = fragment.xpath("./table/tr")
	assert "Colored regions mark deleted DNA" in fragment.text_content()
	assert [cell.text_content() for cell in rows[0]] == ["", ""] + [
		f"Gene {i+1}" for i in range(len(gene_order))] + [""]
	assert len(rows) == len(deletions) + 1
	for i, (row, deletion) in enumerate(zip(rows[1:], deletions)):
		color = colors["".join(sorted(deletion))]
		label, *cells = row
		assert label.text_content() == f"Del #{i+1}"
		assert f"color: #{color};" in label[0].get("style")
		left_flank, *cells, right_flank = cells
		for flank in (left_flank, right_flank):
			assert flank.text_content() == ""
		assert len(cells) == len(gene_order)
		for gene, cell in zip(gene_order, cells):
			assigned_fill = f"background-color: #{color};" in cell[0].get("style")
			assert assigned_fill == (gene in deletion)
			assert cell.text_content() == ""


def test_complementation_results_match_deletions_in_alphabetical_columns() -> None:
	deletionlib = load_deletionlib()
	gene_order = list("FADBEC")
	deletions = [list("ADF"), list("BDE"), list("CE")]
	colors = {"ADF": "843b62", "BDE": "006d77", "CE": "5a3e85"}
	markup = deletionlib.make_complementation_table(gene_order, deletions, colors)
	fragment = lxml.html.fragment_fromstring(markup, create_parent="div")
	rows = fragment.xpath("./table/tr")
	assert [cell.text_content() for cell in rows[0]] == ["Deletion", *list("ABCDEF")]
	expected = [["-", "+", "+", "-", "+", "-"],
		["+", "-", "+", "-", "-", "+"], ["+", "+", "-", "+", "-", "+"]]
	assert [[cell.text_content() for cell in row[1:]] for row in rows[1:]] == expected
	for i, row in enumerate(rows[1:]):
		assert row[0].text_content() == f"Del #{i+1}"
		color = colors[''.join(sorted(deletions[i]))]
		assert f"color: #{color};" in row[0][0].get("style")


def test_complementation_prompt_asks_for_left_to_right_order_without_first_letter_hint() -> None:
	deletionlib = load_deletionlib()
	markup = deletionlib.write_question_text(list("FADBEC"), [list("ADF")],
		{"ADF": "843b62"}, english_word=False, question_type="mc")
	fragment = lxml.html.fragment_fromstring(markup, create_parent="div")
	text = fragment.text_content()
	assert not fragment.xpath(".//ul")
	assert "The first gene" not in text
	assert "left to right on the deletion map" in text
	assert "complementation (wild-type phenotype)" in text
	assert "failure to complement (mutant phenotype; the deletion uncovers the mutation)" in text
	assert "Enter your answer in the blank" not in text
	fib = deletionlib.write_question_text(list("FADBEC"), [list("ADF")],
		{"ADF": "843b62"}, english_word=False, question_type="fib")
	assert "Enter all six (6) gene letters in order without spaces or commas" in fib


def test_medium_word_questions_mix_five_and_six_genes(monkeypatch: pytest.MonkeyPatch) -> None:
	"""One Medium run must support both sizes with matching evidence and answer keys."""
	mapping = lib_test_utils.import_from_repo_path(
		'problems/inheritance-problems/chromosome_visuals/deletion_gene_mapping.py')
	monkeypatch.setattr(sys, 'argv', [mapping.__file__, '--words', '--medium', '--fib'])
	words_by_size = {5: 'STONE', 6: 'PALEST'}
	monkeypatch.setattr(mapping.deletionwordlib, 'get_gene_word_bank',
		lambda length: [words_by_size[length]])
	args = mapping.parse_arguments()
	for seed, count in ((1, 5), (0, 6)):
		monkeypatch.setattr(mapping.deletionlib, 'random', random.Random(seed))
		item = mapping.write_question(count, args)
		assert item.answers_list == [words_by_size[count]]
		root = lxml.html.fragment_fromstring(item.question_text, create_parent=True)
		columns = root.xpath('.//table')[1].xpath('./tr')[0][1:]
		assert len(columns) == count


def test_word_mapping_fills_requested_choice_count(monkeypatch: pytest.MonkeyPatch) -> None:
	mapping = lib_test_utils.import_from_repo_path(
		'problems/inheritance-problems/chromosome_visuals/deletion_gene_mapping.py')
	anagrams = {'AEST': {'EAST', 'EATS', 'SEAT', 'TEAS'}, 'ABDE': {'BADE', 'BEAD'}}
	monkeypatch.setattr(mapping.deletionwordlib, '_dictionary_anagrams', lambda _: anagrams)
	monkeypatch.setattr(sys, 'argv', [mapping.__file__, '--words', '-g', '4', '-c', '4'])
	args = mapping.parse_arguments()
	item = mapping.write_question(1, args)
	assert len(item.choices_list) == 4
