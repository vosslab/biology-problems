import importlib

import lxml.html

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
	assert [cell.text_content() for cell in rows[0][2:-1]] == [
		f"Gene {index}" for index in range(1, len(gene_order) + 1)]
	assert len(rows) == len(deletions) + 1
	for row, deletion in zip(rows[1:], deletions):
		color = colors["".join(sorted(deletion))]
		assert f"color: #{color};" in row[0][0].get("style")
		cells = row[2:-1]
		assert len(cells) == len(gene_order)
		for gene, cell in zip(gene_order, cells):
			assigned_fill = f"background-color: #{color};" in cell[0].get("style")
			assert assigned_fill == (gene in deletion)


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


def test_word_bank_supplies_the_requested_number_of_distinct_choices() -> None:
	visuals_dir = lib_test_utils.repo_abs_path('problems/inheritance-problems/chromosome_visuals')
	with lib_test_utils.temp_sys_path(visuals_dir):
		deletionwordlib = importlib.import_module('chromosome_lib.deletionwordlib')
	num_choices = 8
	words = deletionwordlib.get_mc_gene_word_bank(5, num_choices)
	assert words
	for word in words:
		choices, answer = deletionwordlib.generate_mc_distractors(list(word), num_choices)
		assert len(choices) == len(set(choices)) == num_choices, word
		assert answer in choices, word
