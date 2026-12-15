
import re

from lib_test_utils import import_from_repo_path

import lxml.etree
import lxml.html
import pytest

from bpq_chains.writer import MatchingPart


def test_ascus_table_preserves_genotypes_counts_and_gene_colors() -> None:
	tetradlib = import_from_repo_path('problems/inheritance-problems/gene_mapping/tetradlib.py')
	colors = ['003FFF', '007A00', 'A719DB']
	for genes, side_by_side in (('dx', False), ('dnx', True)):
		tetrads = tetradlib.get_all_possible_tetrads(genes)
		counts = {tetrad: (index + 1) * 100 for index, tetrad in enumerate(tetrads)}
		total = sum(counts.values())
		markup = tetradlib.make_progeny_html_table(
			counts, total, colors[:len(genes)], asci_side_by_side=side_by_side)
		document = lxml.etree.fromstring(('<root>' + markup + '</root>').encode())
		ascus_cells = document.xpath('.//td[*[@role="img"]]')
		calculation, = document.xpath('.//table[tr/td[@data-pair]]')
		data_rows = calculation.xpath('./tr[td[@data-pair]]')
		rendered_sets = zip(ascus_cells, data_rows, sorted(counts), strict=True)
		for number, (cell, row, tetrad) in enumerate(rendered_sets, 1):
			spores = cell.xpath('.//*[@data-genotype]')
			assert sorted(node.get('data-genotype') for node in spores) == sorted(tetrad)
			count_text = f'{counts[tetrad]:,d}'
			caption, = cell.xpath('./div')
			assert ''.join(caption.itertext()) == f'Set {number}: {count_text} tetrads'
			assert caption.findtext('strong') == f'Set {number}:'
			assert row.findtext('th') == str(number)
			assert row.xpath('./td[last()]/text()') == [count_text]
			spore_texts = [''.join(spore.itertext()) for spore in row.xpath('./td[position() <= 4]')]
			assert sorted(spore_texts) == sorted(tetrad)
			for spore in spores:
				features = spore.xpath('.//*[@data-gene]')
				assert [node.get('data-gene') for node in features] == [
					allele for allele in spore.get('data-genotype') if allele != '+']
				for node in features:
					assert node.get('fill') == '#' + colors[genes.index(node.get('data-gene'))]
		assert len(calculation.xpath('.//td[@data-pair]')) == len(counts) * len(genes) * (len(genes) - 1) // 2
		assert calculation.xpath('./tr[last()]/td')[0].text == f'{total:,d}'


def test_tetradlib_ditype_and_tetratype_helpers():
	tetradlib = import_from_repo_path("problems/inheritance-problems/gene_mapping/tetradlib.py")
	tetradlib.debug = False

	ditype = tetradlib.make_ditype_from_genotype_str("++", "ab")
	assert ditype == ("++", "++", "ab", "ab")

	tetratype = tetradlib.make_tetratype_from_genotype_strings("++", "+b", "ab")
	assert set(tetratype) == {"++", "+b", "a+", "ab"}


def test_tetradlib_all_ditypes_small():
	tetradlib = import_from_repo_path("problems/inheritance-problems/gene_mapping/tetradlib.py")
	tetradlib.debug = False
	all_ditypes = tetradlib.get_all_ditype_tetrads("ab")
	assert len(all_ditypes) == 2


def test_two_gene_distance_skips_ambiguous_parental_counts() -> None:
	generator = import_from_repo_path(
		"problems/inheritance-problems/gene_mapping/tetrad_unordered_2_gene-find_distance.py"
	)
	assert generator.construct_progeny_counts(32, 1200) is None
	counts = generator.construct_progeny_counts(20, 1200)
	assert sum(counts.values()) == 1200
	assert (counts['tt'] / 2 + 3 * counts['npd']) * 100 / 1200 == 20


def test_tetrad_chain_distance_choices_vary_counts_in_the_supplied_equation() -> None:
	generator = import_from_repo_path('problems/inheritance-problems/gene_mapping/tetrad_chain_lib.py')
	tt_sets, npd_sets, pd_sets = [1176, 1710], [27, 120], [850, 1571]
	choices, answer = generator.distance_choices(tt_sets, npd_sets, pd_sets)
	worksheet_counts = {0, *tt_sets, *npd_sets, *pd_sets}
	inputs = set()
	for choice in choices:
		document = lxml.html.fragment_fromstring(choice, create_parent=True)
		tt_operand, npd_operand = document.xpath('./strong/span')
		tt_text, npd_text = tt_operand.text_content(), npd_operand.text_content()
		assert tt_operand.get('style') == 'color: #460a5c;'
		assert npd_operand.get('style') == 'color: #004f00;'
		assert document.xpath('./span[@style="color: #666666;"]/text()') == [
			'(\u00bd \u00d7', '+ 3 \u00d7', ') \u00f7 5,454 \u00d7 100',
		]
		prefix = f'(\u00bd \u00d7 {tt_text} + 3 \u00d7 {npd_text}) \u00f7 5,454 \u00d7 100 \u2248 '
		match = re.fullmatch(re.escape(prefix) + r'(\d+\.\d) cM', document.text_content())
		assert match is not None
		tt, npd = (tuple(int(count.replace(',', '')) for count in re.findall(r'[\d,]+', term))
			for term in (tt_text, npd_text))
		assert set(tt + npd) <= worksheet_counts
		inputs.add((tt, npd))
		assert float(match[1]) == pytest.approx((sum(tt) / 2 + 3 * sum(npd)) / 5454 * 100, abs=0.05)
		if choice == answer:
			assert tt_text == '(1,176 + 1,710)'
			assert npd_text == '(27 + 120)'
	assert answer in choices
	assert len(inputs) == len(choices) == 4


@pytest.mark.parametrize(('short_exam', 'question_count'), [(False, 22), (True, 10)])
def test_three_gene_chain_scores_only_blank_classification_columns(short_exam, question_count) -> None:
	generator = import_from_repo_path(
		'problems/inheritance-problems/gene_mapping/three_gene_tetrad_chain.py')
	chain = generator.make_chain(short_exam=short_exam)
	worksheet = lxml.html.fragment_fromstring(chain.setup_html, create_parent=True)
	blank_cells = [cell for cell in worksheet.xpath('.//td[@data-pair]') if not cell.text_content().strip()]
	blank_pairs = {cell.get('data-pair').upper() for cell in blank_cells}
	matching = [part for part in chain.parts if isinstance(part, MatchingPart)]
	letters = [part.stem_html.split('<strong>')[1].split('</strong>')[0] for part in matching]
	assert {pair.replace('&ndash;', '') for pair in letters} == blank_pairs
	graded_assignments = sum(len(part.prompts_html) for part in matching)
	assert graded_assignments == len(blank_cells)
	assert graded_assignments + len(chain.parts) - len(matching) == question_count
	assert 'Which gene order fits the data?' in chain.parts[-1].question_text
	assert len(chain.parts[-1].choices_list) == 3
	worksheet_colors = {
		label.text_content(): label.get('style').split(';', 1)[0]
		for label in worksheet.xpath('.//th/span[starts-with(@style, "color:")]')
	}
	for choice in chain.parts[-1].choices_list:
		labels = lxml.html.fragment_fromstring(choice, create_parent=True).xpath('./strong/span')
		assert len(labels) == 3
		assert {label.text_content(): label.get('style').split(';', 1)[0] for label in labels} == worksheet_colors
