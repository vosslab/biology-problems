#!/usr/bin/env python3
"""Count gametes, offspring genotypes, and offspring phenotypes for one multigene cross."""

# Local repo modules
import bptools
import cross_table
import unique_counts_lib
from bpq_chains.writer import QuestionChain, collect_and_write_chains, make_chain_parser


#============================================
def make_chain(num_genes: int) -> QuestionChain:
	"""Draw two parents once and write four parts using their shared worksheet."""
	scenario = unique_counts_lib.make_scenario(num_genes)
	first, second = [parent['genotype'] for parent in scenario['parents']]
	names = unique_counts_lib.parent_labels(scenario)
	counts = unique_counts_lib.count_outcomes(scenario)
	setup_html = cross_table.make_work_table(first, names, second, last_step='phenotypes')
	setup_html += ('<p>Assume independent assortment and complete dominance at every locus. '
		'Use the blank cells for your work.</p>')
	gametes = cross_table.color_count_term('gametes')
	genotypes = cross_table.color_count_term('genotypes')
	phenotypes = cross_table.color_count_term('phenotypes')
	questions = (
		('gametes', counts['gametes'][0], f'How many unique {gametes} can {names[0]} produce?'),
		('gametes', counts['gametes'][1], f'How many unique {gametes} can {names[1]} produce?'),
		('genotypes', counts['genotypes'],
			f'How many unique offspring {genotypes} can this cross produce?'),
		('phenotypes', counts['phenotypes'],
			f'How many unique offspring {phenotypes} can this cross produce?'),
	)
	parts = []
	for number, (kind, count, question) in enumerate(questions, 1):
		choices, answer = unique_counts_lib.generate_choices(count, num_genes, 5, kind, hint=False)
		parts.append(bptools.formatBB_MC_Question(number, f'<p>{question}</p>', choices, answer))
	return QuestionChain(setup_html, parts)


#============================================
def main() -> None:
	"""Write the shared worksheet and four scored questions."""
	parser = make_chain_parser(description=__doc__)
	parser.add_argument('-g', '--num-genes', type=int, choices=range(2, 21), default=4, metavar='N',
		help='Number of genes per parent, from 2 to 20 (default: 4).')
	args = parser.parse_args()
	collect_and_write_chains(lambda: make_chain(args.num_genes), args=args)


if __name__ == '__main__':
	main()
