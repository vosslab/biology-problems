#!/usr/bin/env python3
"""Classify unordered tetrads, infer linkage, and estimate distance for two genes."""

# Local Repo Modules
import bpq_chains.writer
import bptools
import tetrad_chain_lib
import tetrad_map_class_lib
import tetradlib


#============================================
def make_chain() -> bpq_chains.writer.QuestionChain:
	"""Use one linked draw so the map distance is meaningful."""
	mapping = tetrad_map_class_lib.TetradMappingClass(2, debug=False)
	mapping.setup_question()
	tetrads = mapping.progeny_tetrads_count_dict
	distance = mapping.distances_dict[(1, 2)]
	if not tetrad_chain_lib.vary_parental_count(tetrads, mapping.tetrads_by_class['pd'], [distance]):
		raise ValueError('Could not draw a fractional two-gene tetrad distance')
	total = sum(tetrads.values())
	first, second = mapping.parental_genotypes_tuple
	setup = (
		f'<p>Two haploid yeast strains, <code>{first}</code> and <code>{second}</code>, '
		'were crossed. A plus sign marks a wildtype allele. Record each set&#39;s '
		'classification in the blank column.</p>'
		+ tetrad_chain_lib.DISTANCE_FORMULA
		+ tetradlib.make_progeny_html_table(tetrads, total, asci_side_by_side=True)
	)
	types = [mapping.tetrads_by_class[kind] for kind in ('pd', 'npd', 'tt')]
	matches = [types.index(tetrad) for tetrad in sorted(tetrads)]
	prompts = [f'Set {index}' for index in range(1, len(tetrads) + 1)]
	linkage_choices = [
		'Linked. Parental ditypes are much more common than nonparental ditypes.',
		'Linked. Nonparental ditypes are much more common than parental ditypes.',
		'Unlinked. Parental and nonparental ditypes have similar counts.',
		'Unlinked. Tetratypes are less common than parental ditypes.',
	]
	tt_count = tetrads[mapping.tetrads_by_class['tt']]
	npd_count = tetrads[mapping.tetrads_by_class['npd']]
	pd_count = tetrads[mapping.tetrads_by_class['pd']]
	choices, answer = tetrad_chain_lib.distance_choices([tt_count], [npd_count], [pd_count])
	parts = [
		bpq_chains.writer.MatchingPart('<p>Match each tetrad set to its class.</p>',
			prompts, tetrad_chain_lib.CLASS_CHOICES, matches),
		bptools.formatBB_MC_Question(2, '<p>What do the tetrad counts indicate about these genes?</p>',
			linkage_choices, linkage_choices[0]),
		bptools.formatBB_MC_Question(3, '<p>Which calculation uses the correct tetrad counts for the map distance?</p>',
			choices, answer),
	]
	return bpq_chains.writer.QuestionChain(setup, parts)


#============================================
def main() -> None:
	"""Write the two-gene tetrad question chains."""
	bpq_chains.writer.collect_and_write_chains(make_chain)


if __name__ == '__main__':
	main()
