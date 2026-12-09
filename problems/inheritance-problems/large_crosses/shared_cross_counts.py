#!/usr/bin/env python3
"""Count gametes, offspring genotypes, and phenotypes from one four-gene cross."""

import bptools
import cross_table
import unique_counts_lib


#============================================
def make_questions() -> list:
	"""Draw two parents once and reuse their worksheet for all three questions."""
	num_genes = 4
	scenario = unique_counts_lib.make_scenario(num_genes)
	first, second = [parent['genotype'] for parent in scenario['parents']]
	names = unique_counts_lib.parent_labels(scenario)
	counts = unique_counts_lib.count_outcomes(scenario)
	setup = ('<p>Use the worksheet for this cross. Assume independent assortment and '
		'complete dominance at every locus. The blank cells are for your work.</p>'
		+ cross_table.make_work_table(first, names, second, last_step='phenotypes'))
	gametes = cross_table.color_count_term('gametes')
	genotypes = cross_table.color_count_term('genotypes')
	phenotypes = cross_table.color_count_term('phenotypes')
	parts = [
		('gametes', counts['gametes'][0], setup
			+ f'<p>How many unique {gametes} can {names[0]} produce?</p>'),
		('genotypes', counts['genotypes'],
			f'<p>How many unique offspring {genotypes} can this cross produce?</p>'),
		('phenotypes', counts['phenotypes'],
			f'<p>How many unique offspring {phenotypes} can this cross produce?</p>'),
	]
	items = []
	for number, (kind, count, stem) in enumerate(parts, 1):
		choices, answer = unique_counts_lib.generate_choices(count, num_genes, 5, kind, hint=False)
		items.append(bptools.formatBB_MC_Question(number, stem, choices, answer))
	return items


#============================================
def main() -> None:
	parser = bptools.make_arg_parser(description=__doc__)
	parser.set_defaults(duplicates=3)
	args = parser.parse_args()
	items = make_questions()

	def write_question(number: int, _args: object) -> object | None:
		return items[number - 1] if number <= len(items) else None

	bptools.collect_and_write_questions(write_question, args, bptools.make_outfile('MC'))


if __name__ == '__main__':
	main()
