"""Build a shared scenario for the two- and three-point testcross chains."""

# Standard Library
import itertools

# Local repo modules
import gene_map_class_lib
import genemaplib


#============================================
def genotype_choice(genotype: str, dark_colors: list, light_colors: list) -> str:
	"""Use the progeny table's locus colors and allele symbols in the choice."""
	alleles = []
	for allele, dark, light in zip(genotype, dark_colors, light_colors, strict=True):
		style = f'color: #{dark}; background-color: #f8f8f8;' if allele == '+' else (
			f'color: #000000; background-color: #{light};')
		alleles.append(f'<span style="{style}">{allele}</span>')
	return '<span style="font-family: monospace;">' + ''.join(alleles) + '</span>'


#============================================
def draw_cross(num_genes: int) -> gene_map_class_lib.GeneMappingClass:
	"""Draw fractional distances and identifiable crossover classes."""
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
			if (not double_count or counts[ranked[1]] == counts[ranked[2]]
					or double_count != cross.progeny_groups_count_dict[(1, 3)]):
				continue
		distances = []
		for pair in itertools.combinations(cross.gene_letters_str, 2):
			recombinants = cross.get_all_recombinants_for_gene_pair(pair)
			count = sum(counts[genotype] for genotype in recombinants)
			distances.append(genemaplib.testcross_distance(count, cross.progeny_count_int))
		if any(value.denominator == 1 for value in distances) or len(set(distances)) != len(distances):
			continue
		return cross
	raise ValueError('Could not draw a testcross with identifiable crossover classes')


#============================================
def setup_html(cross: gene_map_class_lib.GeneMappingClass) -> str:
	"""Explain the cross and show the shared progeny table."""
	labels = [f'<i>{gene.upper()}</i>' for gene in cross.gene_letters_str]
	loci = ', '.join(labels[:-1]) + ' and ' + labels[-1]
	setup = (
		f'<p>A female fruit fly heterozygous for genes {loci} was crossed with '
		'a male homozygous recessive at those loci. The offspring phenotypes reveal '
		'the allele combinations in the female gametes. A plus sign denotes a wildtype '
		'allele, and a lowercase letter denotes a recessive allele.</p>'
	)
	counts = cross.get_progeny_html_table()
	phenotypes = cross.get_phenotype_info()
	if cross.num_genes_int == 3:
		return (setup + '<div style="display: flex; flex-wrap: wrap; align-items: flex-start; '
			'max-inline-size: 880px; gap: 16px;">'
			+ '<div style="flex: 1 1 365px; min-inline-size: 0;">' + phenotypes + '</div>'
			+ '<div style="max-inline-size: 100%;">' + counts + '</div></div>')
	return setup + counts + phenotypes
