"""Keep the requested size of a gene-tree bank with repeated candidate topologies."""

import lib_test_utils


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
