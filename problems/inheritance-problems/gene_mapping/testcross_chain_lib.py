"""Build a shared scenario for the two- and three-point testcross chains."""

# Local repo modules
import gene_map_class_lib


def draw_cross(num_genes: int) -> gene_map_class_lib.GeneMappingClass:
	"""Draw counts that distinguish the parental and double-crossover classes."""
	for _ in range(100):
		cross = gene_map_class_lib.GeneMappingClass(num_genes)
		cross.question_type = 'mc'
		cross.setup_question()
		counts = cross.genotype_counts
		ranked = sorted(counts, key=counts.get)
		if (set(ranked[-2:]) != set(cross.parental_genotypes_tuple)
				or counts[ranked[-2]] == counts[ranked[-3]]):
			continue
		if num_genes == 3:
			double_count = sum(counts[genotype] for genotype in ranked[:2])
			if (counts[ranked[1]] == counts[ranked[2]]
					or double_count != cross.progeny_groups_count_dict[(1, 3)]):
				continue
		return cross
	raise ValueError('Could not draw a testcross with identifiable crossover classes')


def setup_html(cross: gene_map_class_lib.GeneMappingClass) -> str:
	"""Explain the cross and show the shared progeny table."""
	labels = [f'<i>{gene.upper()}</i>' for gene in cross.gene_letters_str]
	loci = ', '.join(labels[:-1]) + ' and ' + labels[-1]
	setup = (
		f'<p>A female fruit fly heterozygous for genes {loci} was crossed with '
		'a male homozygous recessive at those loci. The offspring phenotypes reveal '
		'the allele combinations in the female gametes. A plus sign denotes a wildtype '
		'allele, and a lowercase letter denotes a recessive allele.</p>'
		+ cross.get_progeny_html_table()
		+ cross.get_phenotype_info()
	)
	return setup
