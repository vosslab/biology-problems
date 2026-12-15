
import fractions
import random
import re
import string

import lxml.etree
import lxml.html
import pytest

from lib_test_utils import import_from_repo_path


def test_fly_gene_descriptions_use_question_colors_for_all_phenotypes():
	gml = import_from_repo_path('problems/inheritance-problems/gene_mapping/genemaplib.py')
	flies = import_from_repo_path('problems/inheritance-problems/gene_mapping/phenotypes_for_flies.py')
	colors = ['003FFF', '007A00', 'A719DB']
	for gene in string.ascii_lowercase:
		portraits = []
		for color in colors:
			markup = gml.get_phenotype_info(gene, flies.phenotype_dict, [color])
			assert '<metadata>' not in markup
			assert 'creativecommons.org' not in markup
			document = lxml.etree.fromstring(('<root>' + markup + '</root>').encode())
			portrait, = document.xpath('//*[@data-phenotype]')
			assert portrait.get('data-phenotype') == flies.phenotype_dict[gene]
			assert portrait.get('data-gene-color') == '#' + color
			assert flies.phenotype_dict[flies.phenotype_dict[gene]] in ''.join(document.itertext())
			portraits.append(portrait)
		heads = [node.xpath('.//*[@data-part="face"]')[0][0].get('fill') for node in portraits]
		assert len(set(heads)) == 1
		wings = [lxml.etree.tostring(node.xpath('.//*[@data-part="wings"]')[0]) for node in portraits]
		assert len(set(wings)) == 3


def test_genemaplib_small_pure_helpers():
	genemaplib = import_from_repo_path("problems/inheritance-problems/gene_mapping/genemaplib.py")
	assert genemaplib.is_almost_integer(5.0000001) is True
	assert genemaplib.is_almost_integer(5.001) is False

	random.seed(0)
	a, b = genemaplib.split_number_in_two(100, 0.5)
	assert a + b == 100
	assert 0 <= a <= 100
	assert 0 <= b <= 100

	assert genemaplib.invert_genotype("+b+d", "abcd") == "a+c+"
	assert genemaplib.flip_gene_by_letter("+b+d", "b", "abcd") == "+++d"
	assert genemaplib.flip_gene_by_index("+b+d", 2, "abcd") == "+++d"
	assert genemaplib.crossover_after_index("++++", 2, "adcb") == "+bc+"


def test_two_point_choices_avoid_distance_giveaway():
	import re
	gmc = import_from_repo_path("problems/inheritance-problems/gene_mapping/gene_map_class_lib.py")
	mapping = gmc.GeneMappingClass.__new__(gmc.GeneMappingClass)
	mapping.num_genes_int = 2
	mapping.gene_letters_str = "dx"
	mapping.gene_order_str = "dx"
	mapping.parental_genotypes_tuple = ("dx", "++")
	mapping.progeny_count_int = 28000
	for counts in [(12290, 12322, 1666, 1722), (12290, 12322, 1694, 1694)]:
		mapping.genotype_counts = dict(zip(("dx", "++", "d+", "+x"), counts))
		for count in (4, 6, 10):
			choices, answer = mapping.make_choices(num_choices=count)
			values = [float(re.search(r"([0-9.]+) cM", choice)[1]) for choice in choices]
			assert choices.count(answer) == 1
			assert "12.10 cM" in answer
			assert values == sorted(set(values))
			assert min(values) < 12.10 < max(values)
			assert 2 * sum(v >= 49 for v in values) <= len(values) - 1
			if count <= 6:
				assert len(choices) == count


def test_three_point_distractors_prefer_single_genotype_swaps():
	gmc = import_from_repo_path('problems/inheritance-problems/gene_mapping/gene_map_class_lib.py')
	mapping = gmc.GeneMappingClass.__new__(gmc.GeneMappingClass)
	mapping.genotype_counts = dict(zip('abcdefgh', (1, 2, 4, 8, 16, 32, 64, 128)))
	mapping.progeny_count_int = 1000
	preferred = set('abcd')
	used = {tuple(sorted(preferred))}
	choices = mapping.add_combinations(4, used, 3, preferred)
	assert len(choices) == 3
	assert all(len(set(combo) & preferred) == 3 for combo in used if set(combo) != preferred)


def test_three_point_short_exam_names_every_pair_and_shows_expected_double_crossovers(monkeypatch):
	generator = import_from_repo_path(
		'problems/inheritance-problems/gene_mapping/three_point_testcross_chain.py')
	mapping_type = generator.gene_map_class_lib.GeneMappingClass
	cross = mapping_type.__new__(mapping_type)
	cross.gene_letters_str = 'abc'
	cross.gene_order_str = 'acb'
	cross.parental_genotypes_tuple = ('+++', 'abc')
	cross.genotype_counts = {'+++': 330, 'abc': 340, 'a++': 57, '+bc': 63,
		'+b+': 91, 'a+c': 99, '++c': 8, 'ab+': 12}
	cross.progeny_count_int = 1000
	cross.dark_colors = ['000000'] * 3
	cross.light_colors = ['ffffff'] * 3
	monkeypatch.setattr(generator.testcross_chain_lib, 'draw_cross', lambda num_genes: cross)
	monkeypatch.setattr(generator.testcross_chain_lib, 'setup_html', lambda cross: '<p>Testcross.</p>')

	short = generator.make_chain(short_exam=True)
	full = generator.make_chain()
	assert len(full.parts) == 11
	assert len(short.parts) == 8
	setup = lxml.html.fragment_fromstring(short.setup_html, create_parent=True).text_content()
	reminder = 'Genes A and C are 14.0 cM apart. Genes B and C are 21.0 cM apart.'
	assert reminder in setup
	assert sum('Choose two answers.' in part.question_text for part in short.parts) == 3
	distance, = [part for part in short.parts if 'gives the map distance' in part.question_text]
	stem = lxml.html.fragment_fromstring(distance.question_text).text_content()
	assert stem == 'Which calculation gives the map distance between genes A and B?'
	assert distance.answer_text.endswith('31.0 cM')
	assert not any('represents the double crossovers' in part.question_text for part in short.parts)
	for chain in (full, short):
		gene_order, = [part for part in chain.parts if 'Which gene order' in part.question_text]
		order_stem = lxml.html.fragment_fromstring(gene_order.question_text, create_parent=True).text_content()
		assert (reminder in order_stem) == (chain is short)
		assert '31.0 cM' not in order_stem
		for choice in gene_order.choices_list:
			labels = lxml.html.fragment_fromstring(choice, create_parent=True).xpath('./strong/span')
			assert sorted(label.text_content() for label in labels) == ['A', 'B', 'C']
		stem = lxml.html.fragment_fromstring(chain.parts[-1].question_text).text_content()
		assert '1,000 \u00d7 0.14 \u00d7 0.21 \u2248 29' in stem
	interference = lxml.html.fragment_fromstring(short.parts[-1].answer_text, create_parent=True)
	assert interference.xpath('.//span[@style="color: #666666;"]/text()') == ['29']
	assert interference.text_content().endswith('31.0%')


def test_interference_choices_keep_one_denominator_when_rounded_results_coincide():
	generator = import_from_repo_path(
		'problems/inheritance-problems/gene_mapping/three_point_testcross_chain.py')
	rates = (fractions.Fraction(2, 5), fractions.Fraction(1, 4))
	item = generator.interference_question(1, 13648, 204720, rates, 6808, 39020)
	choices = [lxml.html.fragment_fromstring(choice, create_parent=True) for choice in item.choices_list]
	assert len(choices) == 4
	assert all(choice.xpath('.//span[@style="color: #666666;"]/text()') == ['20,472'] for choice in choices)


@pytest.mark.parametrize(('script', 'kwargs', 'distance_count', 'precision'), [
	('two_point_testcross_chain', {}, 1, 1),
	('three_point_testcross_chain', {}, 3, 1),
	('three_point_testcross_chain', {'short_exam': True}, 1, 1),
	('two_gene_tetrad_chain', {}, 1, 2),
	('three_gene_tetrad_chain', {}, 3, 2),
	('three_gene_tetrad_chain', {'short_exam': True}, 3, 2),
])
def test_gene_mapping_chains_use_fractional_keys_and_uniform_precision(script, kwargs, distance_count, precision):
	generator = import_from_repo_path(f'problems/inheritance-problems/gene_mapping/{script}.py')
	distance_items = [part for part in generator.make_chain(**kwargs).parts if hasattr(part, 'answer_text')
		and part.answer_text.endswith(' cM') and 'map distance' in part.question_text]
	assert len(distance_items) == distance_count
	for item in distance_items:
		distances = set()
		for choice in item.choices_list:
			calculation = lxml.html.fragment_fromstring(choice, create_parent=True).text_content()
			assert '\u2248' in calculation
			result = re.search(rf'\d+\.(\d{{{precision}}}) cM$', calculation)
			assert result is not None
			distances.add(result[0])
			if choice == item.answer_text:
				assert int(result[1]) != 0
		assert len(distances) == len(item.choices_list)
