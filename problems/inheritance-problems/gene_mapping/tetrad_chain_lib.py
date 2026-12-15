"""Share classification labels and map-distance choices across tetrad chains."""

# Standard Library
import random
from fractions import Fraction

# Local Repo Modules
import bptools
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
def vary_parental_count(tetrads: dict[tuple, int], parental_tetrad: tuple, distances: list[int]) -> bool:
	"""Vary the total so the displayed distances have nonzero tenths digits."""
	total = sum(tetrads.values())
	# Adding only parental tetrads changes the denominator equally for all pairs.
	additions = list(range((total + 199) // 200, total // 25 + 1))
	random.shuffle(additions)
	for extra in additions:
		if all(round(Fraction(distance * total, total + extra), 1).denominator != 1 for distance in distances):
			tetrads[parental_tetrad] += extra
			return True
	return False


#============================================
def format_set_counts(counts: list[int]) -> str:
	"""Show each worksheet count, grouping multiple sets as one operand."""
	terms = ' + '.join(f'{count:,}' for count in counts) or '0'
	return f'({terms})' if len(counts) > 1 else terms


#============================================
def distance_choices(tt_sets: list[int], npd_sets: list[int], pd_sets: list[int]) -> tuple[list[str], str]:
	"""Keep the worksheet counts visible inside every worked calculation."""
	total = sum(tt_sets) + sum(npd_sets) + sum(pd_sets)
	count_pairs = [
		(tt_sets, npd_sets), # Include every set in each class.
		(tt_sets, []), # Omit the NPD class.
		(tt_sets + npd_sets, []), # Treat NPD sets as TT.
		(tt_sets + npd_sets, npd_sets), # Include NPD sets in both tallies.
		(pd_sets, npd_sets), # Use the PD sets for TT.
	]
	# A pair can have several sets of the same class. Omit one from the tally.
	if len(tt_sets) > 1:
		count_pairs.extend((tt_sets[:i] + tt_sets[i+1:], npd_sets) for i in range(len(tt_sets)))
	if len(npd_sets) > 1:
		count_pairs.extend((tt_sets, npd_sets[:i] + npd_sets[i+1:]) for i in range(len(npd_sets)))

	options = {}
	for tt, npd in count_pairs:
		distance = Fraction(50 * sum(tt) + 300 * sum(npd), total)
		rounded = round(distance, 1)
		numerator = (f'&frac12; &times; <strong>{format_set_counts(tt)}</strong> '
			f'+ 3 &times; <strong>{format_set_counts(npd)}</strong>')
		formula = bptools.colorHTMLText(f'({numerator}) &divide; {total:,} &times; 100', '666666')
		choice = f'{formula} &asymp; {float(rounded):.1f} cM'
		options.setdefault(rounded, choice)
	correct, *wrong = options
	selected = sorted(random.sample(wrong, min(3, len(wrong))) + [correct])
	choices = [options[value] for value in selected]
	answer = options[correct]
	return choices, answer
