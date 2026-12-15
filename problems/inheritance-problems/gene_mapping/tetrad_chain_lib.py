"""Share classification labels and map-distance choices across tetrad chains."""

# Standard Library
import math
import random

# Local Repo Modules
import tetrad_solver_lib


CLASS_CHOICES = ('Parental ditype (PD)', 'Nonparental ditype (NPD)', 'Tetratype (TT)')
DISTANCE_FORMULA = (
	'<p>Map distance (cM) = (&frac12; &times; TT + 3 &times; NPD) &divide; total tetrads '
	'&times; 100. TT and NPD are the numbers of tetrads in those classes.</p>'
)


#============================================
def distance_choices(tt_count: int, npd_count: int, total: int) -> tuple[list[str], str]:
	"""Show worked calculations that distinguish common weighting errors."""
	weights = (
		(0.5, 3), # Perkins estimate.
		(0.5, 0), # Ignore NPD tetrads.
		(0.5, 1), # Count each NPD once.
		(1, 3),   # Count each TT in full.
		(0.5, 6), # Double the contribution from NPD tetrads.
	)
	options = {}
	for tt_weight, npd_weight in weights:
		tt_term = f'&frac12; &times; {tt_count:,}' if tt_weight == 0.5 else f'{tt_count:,}'
		numerator = f'{tt_term} + {npd_weight} &times; {npd_count:,}' if npd_weight else tt_term
		distance = 100 * (tt_weight * tt_count + npd_weight * npd_count) / total
		rounded = round(distance, 2)
		relation = '=' if math.isclose(distance, rounded) else '&asymp;'
		choice = f'<strong>({numerator})</strong> &divide; {total:,} &times; 100 {relation} {rounded:g} cM'
		options.setdefault(rounded, choice)
	correct = round(tetrad_solver_lib.calculate_distance_from_counts(tt_count, npd_count, total), 2)
	wrong = [value for value in options if value != correct]
	selected = sorted(random.sample(wrong, min(3, len(wrong))) + [correct])
	choices = [options[value] for value in selected]
	answer = options[correct]
	return choices, answer
