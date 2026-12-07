import argparse
import string

import lxml.html

import lib_test_utils


SCRIPT = ('problems/inheritance-problems/chromosome_visuals/'
	'unequal_crossover_duplication_meiosis.py')


def test_crossover_at_misaligned_boundaries_changes_both_copy_counts() -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	args = argparse.Namespace(scenarios=[(3, 3, 5, 2, 1, 2)])
	item = module.write_question(1, args)
	stem = lxml.html.fragment_fromstring(item.question_text, create_parent=True)
	parents = stem.xpath('.//table[@role="img"]/@aria-label')
	for label, blocks_before_crossover in zip(parents, (1, 2), strict=True):
		prefix = label.split(' crossover')[0]
		assert prefix.endswith(' breakpoint')
		assert prefix.count('breakpoint') == blocks_before_crossover + 1
	left, first_copy, *_, right = [part.replace('crossover', '').split()
		for part in parents[0].split('breakpoint')]
	assert len(left) == 6 and 'centromere' in left
	loci = ''.join(gene for gene in (*left, *first_copy, *right) if gene != 'centromere')
	assert loci in string.ascii_uppercase
	block = ''.join(first_copy)
	answers = [lxml.html.fromstring(answer) for answer in item.answers_list]
	assert {answer.xpath('./div/text()')[0] for answer in answers} == {
		f'2 copies of {block}', f'4 copies of {block}',
	}
	parent_tokens = [label.replace(' breakpoint', '').split() for label in parents]
	upper, lower = parent_tokens
	upper_cut, lower_cut = upper.index('crossover'), lower.index('crossover')
	assert {answer.xpath('./table/@aria-label')[0].replace(' breakpoint', '') for answer in answers} == {
		' '.join(upper[:upper_cut] + lower[lower_cut + 1:]),
		' '.join(lower[:lower_cut] + upper[upper_cut + 1:]),
	}
	choices = [lxml.html.fromstring(choice) for choice in item.choices_list]
	counts = [int(choice.xpath('./div/text()')[0].split()[0]) for choice in choices]
	assert len(counts) == 5
	assert counts == sorted(set(counts))
