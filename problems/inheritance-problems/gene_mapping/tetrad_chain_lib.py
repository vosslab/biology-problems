"""Share classification labels and map-distance choices across tetrad chains."""

# Standard Library
import math
import random

# Local Repo Modules
import bptools
import tetrad_solver_lib
import tetradlib


CLASS_CHOICES = tuple(bptools.colorHTMLText(f'{name} ({code})', tetradlib.CLASS_COLORS[code])
	for name, code in (('Parental ditype', 'PD'), ('Nonparental ditype', 'NPD'), ('Tetratype', 'TT')))
TT_LABEL = bptools.colorHTMLText('TT', tetradlib.CLASS_COLORS['TT'])
NPD_LABEL = bptools.colorHTMLText('NPD', tetradlib.CLASS_COLORS['NPD'])
DISTANCE_FORMULA = (
	'<p><span style="color: #666666;">'
	f'Map distance (cM) = (&frac12; &times; {TT_LABEL} + 3 &times; {NPD_LABEL}) &divide; total tetrads '
	f'&times; 100.</span> {TT_LABEL} and {NPD_LABEL} are the numbers of tetrads in those classes.</p>'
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
	tt_text = bptools.colorHTMLText(f'<strong>{tt_count:,}</strong>', tetradlib.CLASS_COLORS['TT'])
	npd_text = bptools.colorHTMLText(f'<strong>{npd_count:,}</strong>', tetradlib.CLASS_COLORS['NPD'])
	options = {}
	for tt_weight, npd_weight in weights:
		tt_term = f'<strong>&frac12;</strong> &times; {tt_text}' if tt_weight == 0.5 else tt_text
		numerator = f'{tt_term} + <strong>{npd_weight}</strong> &times; {npd_text}' if npd_weight else tt_term
		distance = 100 * (tt_weight * tt_count + npd_weight * npd_count) / total
		rounded = round(distance, 2)
		relation = '=' if math.isclose(distance, rounded) else '&asymp;'
		formula = bptools.colorHTMLText(f'({numerator}) &divide; {total:,} &times; 100', '666666')
		choice = f'{formula} {relation} {rounded:g} cM'
		options.setdefault(rounded, choice)
	correct = round(tetrad_solver_lib.calculate_distance_from_counts(tt_count, npd_count, total), 2)
	wrong = [value for value in options if value != correct]
	selected = sorted(random.sample(wrong, min(3, len(wrong))) + [correct])
	choices = [options[value] for value in selected]
	answer = options[correct]
	return choices, answer
