"""Keep the requested size of a gene-tree bank with repeated candidate topologies."""

import sys

import pytest

import lib_test_utils


def test_taxon_sampler_excludes_similar_leaf_colors() -> None:
	output = lib_test_utils.import_from_repo_path(
		'problems/inheritance-problems/phylogenetic_trees/treelib/tl_output.py')
	assert 'dy' in output.EXCLUDED_TAXON_PAIRS
	assert 'sw' not in output.EXCLUDED_TAXON_PAIRS
	for clear in (False, True):
		for leaf_count in range(3, 9):
			taxa = output.sample_taxa(leaf_count, clear=clear)
			assert taxa == sorted(set(taxa)) and len(taxa) == leaf_count
			assert all(not set(pair).issubset(taxa) for pair in output.EXCLUDED_TAXON_PAIRS)
			if clear:
				assert set(taxa).isdisjoint('giloqsuvz')


def test_taxon_sampler_tries_another_leaf_when_pair_exclusions_block_the_first(monkeypatch) -> None:
	output = lib_test_utils.import_from_repo_path(
		'problems/inheritance-problems/phylogenetic_trees/treelib/tl_output.py')
	monkeypatch.setattr(output, 'fake_animals', {key: output.fake_animals[key] for key in 'abw'})
	monkeypatch.setattr(output, 'EXCLUDED_TAXON_PAIRS', frozenset({'ab', 'aw'}))
	monkeypatch.setattr(output.random, 'shuffle', lambda candidates: None)
	assert output.sample_taxa(2) == ['b', 'w']


def test_same_tree_choices_fill_after_filtering_equivalent_topologies(monkeypatch) -> None:
	generator = lib_test_utils.import_from_repo_path(
		'problems/inheritance-problems/phylogenetic_trees/gene_tree_matches_plus.py')
	treecode = generator.tl_lookup.tl_treecode.TreeCode
	reference = treecode('((a1b)3(c2d))')
	candidates = [treecode(code) for code in (
		'((a2b)3(c1d))',
		'((a1c)3(b2d))',
		'((a2c)3(b1d))',
		'((a1d)3(b2c))',
		'(((a1b)2c)3d)',
		'(((a1c)2d)3b)',
	)]
	monkeypatch.setattr(generator.tl_lookup, 'get_random_base_tree_code_for_leaf_count',
		lambda _leaves: reference)
	monkeypatch.setattr(generator, 'get_sampled_labeled_treecodes', lambda _leaves: candidates)

	same, different = generator.generate_treecodes_lists(tuple('abcd'), 4)
	assert len({generator.topology_key(tree) for tree in different}) == 4
	assert generator.topology_key(reference) not in {generator.topology_key(tree) for tree in different}
	item = generator.find_same_question(1, 4, same, different)
	assert item is not None
	assert len(set(item.choices_list)) == 4
	assert item.choices_list.count(item.answer_text) == 1


@pytest.mark.parametrize('flags, count', [
	(['--medium'], 6),
	(['--medium', '-c', '4'], 4),
	(['--num-choices', '4', '--medium'], 4),
])
def test_medium_gene_tree_preset_respects_explicit_choice_count(monkeypatch, flags, count) -> None:
	generator = lib_test_utils.import_from_repo_path(
		'problems/inheritance-problems/phylogenetic_trees/gene_tree_matches_plus.py')
	monkeypatch.setattr(sys, 'argv', ['gene_tree_matches_plus.py', *flags])
	args = generator.parse_arguments()
	assert args.num_choices == count
	assert args.num_leaves == 6
