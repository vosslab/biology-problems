"""Shared HTML renderers for chromosome diagrams."""

import html


COLOR_SCALES = {
	'red': ['coral', '#ffe7de', 'crimson'],
	'blue': ['deepskyblue', '#e1f3fe', 'royalblue'],
}
# Light and Extra light pairs in the hue order of docs/COLOR_PALETTE.md.
HOMOLOG_COLORS = (
	('#FF8080', '#FFCCCC'),  # Red
	('#FFAE80', '#FFDFCC'),  # Dark orange
	('#FFD080', '#FFECCC'),  # Light orange
	('#FFFF80', '#FFFFCC'),  # Dark yellow
	('#BFFF80', '#E6FFCC'),  # Lime green
	('#80FF80', '#CCFFCC'),  # Green
	('#80FFE5', '#CCFFF5'),  # Teal
	('#80FEFF', '#CCFFFF'),  # Cyan
	('#84CDFA', '#CEEBFD'),  # Sky blue
	('#809FFF', '#CCD9FF'),  # Blue
	('#80C0FF', '#CCE6FF'),  # Navy
	('#D78DF2', '#EFD1FA'),  # Purple
	('#FF80D4', '#FFCCEE'),  # Magenta
	('#FF80BF', '#FFCCE6'),  # Pink
)
CHROMOSOME_HEIGHT = 30
DEFAULT_CENTROMERE_WIDTH = 32
INVERSION_LOCUS_WIDTH = 24
INVERSION_TELOMERE_WIDTH = 8
CENTROMERE_OVERHANG = 5
CENTROMERE_HEIGHT = CHROMOSOME_HEIGHT + 2 * CENTROMERE_OVERHANG
CENTROMERE_FILLS = {
	arm_color: shades[1]
	for shades in COLOR_SCALES.values()
	for arm_color in (shades[0], shades[2])
}

CHROMOSOME_TABLE_STYLE = (
	'border-collapse: separate; border-spacing: 0; border: 0; '
	f'height: {CHROMOSOME_HEIGHT}px; color: #000; background-color: #fff;'
)
CHROMOSOME_SHEEN = (
	'linear-gradient(to bottom, rgba(255, 255, 255, 0.25), '
	'rgba(255, 255, 255, 0) 45%, rgba(0, 0, 0, 0.16))'
)
CHROMOSOME_DEPTH_STYLE = (
	'box-shadow: inset 0 2px 0 rgba(255, 255, 255, 0.55), '
	'inset 0 -3px 0 rgba(0, 0, 0, 0.18);'
)
CHROMATIN_TEXTURE_STYLE = (
	f'background-image: {CHROMOSOME_SHEEN}, '
	'linear-gradient(95deg, transparent 0 5px, '
	'rgba(0, 0, 0, 0.09) 5px 7px, rgba(255, 255, 255, 0.08) 7px 8px, '
	'transparent 8px 18px, rgba(0, 0, 0, 0.09) 18px 21px, '
	'rgba(255, 255, 255, 0.08) 21px 22px, transparent 22px 29px, '
	'rgba(0, 0, 0, 0.09) 29px 30px, rgba(255, 255, 255, 0.08) 30px 31px, '
	'transparent 31px 46px, rgba(0, 0, 0, 0.09) 46px 48px, '
	'rgba(255, 255, 255, 0.08) 48px 49px, transparent 49px 59px, '
	'rgba(0, 0, 0, 0.09) 59px 62px, rgba(255, 255, 255, 0.08) 62px 63px, '
	'transparent 63px); background-size: 100% 100%, 79px 100%; '
	'background-origin: border-box; '
	+ CHROMOSOME_DEPTH_STYLE
)
CENTROMERE_STYLE = (
	'display: block; position: relative; box-sizing: border-box; '
	f'height: {CENTROMERE_HEIGHT}px; line-height: {CENTROMERE_HEIGHT - 4}px; '
	f'margin: -{CENTROMERE_OVERHANG + 2}px 0; '
	'border: 2px solid #40474E; border-radius: 6px; text-align: center; '
	'color: #000; font-weight: bold; '
	'background-image: radial-gradient(ellipse at 34% 18%, #fff9, #fff0 70%), '
	f'{CHROMOSOME_SHEEN}; '
	+ CHROMOSOME_DEPTH_STYLE
)
ARM_EDGE_STYLES = {
	'left': 'border-right: 0; border-radius: 6px 0 0 6px;',
	'right': 'border-left: 0; border-radius: 0 6px 6px 0;',
	'middle': 'border-left: 0; border-right: 0;',
	'junction': 'border-left: 0; border-right: 0; position: relative;',
}


def chromatin_texture_style(*, background_position: str = '0 0') -> str:
	"""Return the shared sheen, striation, and inset depth for chromosome material."""
	return CHROMATIN_TEXTURE_STYLE + f'background-position: {background_position}; '


CHROMOSOME_ARM_STYLE = chromatin_texture_style()


def _draw_chevron(position: str, direction: int) -> str:
	flip = ' transform: scaleX(-1);' if direction < 0 else ''
	markup = '<span aria-hidden="true" style="position: absolute; top: 5px; bottom: 5px; '
	markup += f'{position} width: 8px; pointer-events: none;{flip}">'
	# Pair a shadow with a highlight to match the ridges on the Djot inversion loops.
	markup += '<span style="position: absolute; inset: 0; background-color: #0004; '
	markup += 'clip-path: polygon(0 0, 25% 0, 85% 50%, 25% 100%, 0 100%, 60% 50%);"><!-- --></span>'
	markup += '<span style="position: absolute; inset: 0; background-color: #fff4; '
	markup += 'clip-path: polygon(25% 0, 40% 0, 100% 50%, 40% 100%, 25% 100%, 85% 50%);"><!-- --></span>'
	return markup + '</span>'


def draw_arm(color: str, edge: str, label: str = '', *, mark_junction: bool = False,
		textured: bool = True, chevron_direction: int = 0, background_image: str = '') -> str:
	"""Render an arm cell with optional texture, directional chevrons, or a junction."""
	cell = f'<td style="background-color: {color}; border: 2px solid black; padding: 0; '
	if mark_junction or chevron_direction:
		cell += 'position: relative; '
	cell += ARM_EDGE_STYLES[edge]
	if chevron_direction:
		cell += f' background-image: {CHROMOSOME_SHEEN}; '
		cell += CHROMOSOME_DEPTH_STYLE
	elif background_image:
		cell += f' background-image: {background_image};'
	elif textured:
		cell += ' ' + CHROMOSOME_ARM_STYLE
	cell += '" align="center">'
	label_style = 'display: block; padding: 0 1px; font-size: small; '
	if chevron_direction:
		label_style += 'position: relative; z-index: 1; '
	cell += '<span style="' + label_style
	cell += 'color: #000; font-weight: bold; '
	cell += 'text-shadow: -0.5px 0 0 #fff, 0.5px 0 0 #fff, 0 -0.5px 0 #fff, 0 0.5px 0 #fff; '
	content = label if label else '<!-- -->'
	cell += f'line-height: {CHROMOSOME_HEIGHT - 4}px;">{content}</span>'
	if chevron_direction:
		cell += _draw_chevron('left: 5px;', chevron_direction)
		if not mark_junction:
			cell += _draw_chevron('right: -1px;', chevron_direction)
	if edge == 'junction' or mark_junction:
		cell += '<span aria-hidden="true" style="position: absolute; top: 0; bottom: 0; '
		cell += 'right: -4px; width: 8px; z-index: 1; pointer-events: none;">'
		# Both bands follow the same centerline, leaving 1 px of black on each side.
		cell += '<span style="position: absolute; inset: 0; background-color: #131313; '
		cell += 'clip-path: polygon(6.25% 0, 43.75% 16.667%, 6.25% 33.333%, 43.75% 50%, '
		cell += '6.25% 66.667%, 43.75% 83.333%, 6.25% 100%, 56.25% 100%, 93.75% 83.333%, '
		cell += '56.25% 66.667%, 93.75% 50%, 56.25% 33.333%, 93.75% 16.667%, 56.25% 0);"><!-- --></span>'
		cell += '<span style="position: absolute; inset: 0; background-color: #fff; '
		cell += 'clip-path: polygon(18.75% 0, 56.25% 16.667%, 18.75% 33.333%, 56.25% 50%, '
		cell += '18.75% 66.667%, 56.25% 83.333%, 18.75% 100%, 43.75% 100%, 81.25% 83.333%, '
		cell += '43.75% 66.667%, 81.25% 50%, 43.75% 33.333%, 81.25% 16.667%, 43.75% 0);"><!-- --></span>'
		cell += '</span>'
	cell += '</td>'
	return cell


def draw_centromere(left_color: str, right_color: str, width: int, label: int | str = '') -> str:
	"""Render a rounded collar that extends above and below the joined arms."""
	fill_color = CENTROMERE_FILLS.get(left_color, '#e6eaf0')
	# Continue the chromosome behind the rounded collar so its corners reveal no white gaps.
	cell = '<td style="border: 0; border-top: 2px solid black; border-bottom: 2px solid black; padding: 0; '
	cell += f'background-color: {left_color}; background-image: {CHROMOSOME_SHEEN}, '
	cell += f'linear-gradient(to right, {left_color} 50%, {right_color} 50%);">'
	cell += f'<span style="min-width: {width}px; background-color: {fill_color}; {CENTROMERE_STYLE}">'
	cell += f'{label if label != "" else "<!-- -->"}</span></td>'
	return cell


def chromosome_table(widths: tuple[float, ...], cells: tuple[str, ...], description: str = '',
		*, has_centromere: bool = False, fixed_width: bool = False) -> str:
	"""Assemble ordered chromosome cells using their arm and centromere widths."""
	accessible_name = f' role="img" aria-label="{html.escape(description)}"' if description else ''
	# Table snapshots crop to the table box, so keep the raised collar within that box.
	padding = f' padding: {CENTROMERE_OVERHANG + 1}px 0;' if has_centromere else ''
	size = f' width: {sum(widths)}px; table-layout: fixed;' if fixed_width else ''
	table = f'<table{accessible_name} style="{CHROMOSOME_TABLE_STYLE}{padding}{size}">'
	if fixed_width:
		# Firefox needs explicit column widths when laying out a fixed-width chromosome.
		table += '<colgroup>' + ''.join(f'<col style="width: {width}px;" />' for width in widths) + '</colgroup>'
	else:
		for width in widths:
			table += f'<colgroup width="{width}"></colgroup>'
	return table + '<tr>' + ''.join(cells) + '</tr></table>'


def _draw_banded_arm(colors: list[str], edge: str, band_width: int) -> str:
	# Soften just the boundaries and leave a solid center in each band.
	stops = [f'{colors[0]} 0']
	for index, (before, after) in enumerate(zip(colors, colors[1:]), start=1):
		boundary = index * band_width
		stops.extend((f'{before} {boundary - 1.5}px', f'{after} {boundary + 1.5}px'))
	stops.append(f'{colors[-1]} 100%')
	gradient = f'linear-gradient(to right, {", ".join(stops)})'
	return draw_arm(colors[0], edge, background_image=gradient)


def draw_banded_chromosome(left_arm: str, right_arm: str,
		band_styles: dict[str, tuple[str, str]] | None = None) -> str:
	"""Draw ordered band segments with a fill and an accessible name for each symbol."""
	if band_styles is None:
		band_styles = {
			'D': ('#333333', 'charcoal'),
			'M': ('#666666', 'dark gray'),
			'G': ('#999999', 'medium gray'),
			'L': ('#EEEEEE', 'light gray'),
		}
	left = [band_styles[band] for band in left_arm]
	right = [band_styles[band] for band in right_arm]
	band_width = 12
	widths = (band_width * len(left), DEFAULT_CENTROMERE_WIDTH, band_width * len(right))
	cells = (
		_draw_banded_arm([fill for fill, _ in left], 'left', band_width),
		draw_centromere(left[-1][0], right[0][0], DEFAULT_CENTROMERE_WIDTH),
		_draw_banded_arm([fill for fill, _ in right], 'right', band_width),
	)
	left_description = ', '.join(tone for _, tone in left)
	right_description = ', '.join(tone for _, tone in right)
	description = f'From left to right: {left_description}; centromere; {right_description}.'
	return chromosome_table(widths, cells, description, has_centromere=True, fixed_width=True)


def merge_tables(table_list: list[str]) -> str:
	table = '<table style="border-collapse: collapse; border: 0px solid white;">'
	for chromo_table in table_list:
		table += f'<tr><td align="left">{chromo_table}</td></tr>'
	return table + '</table>'


def chromosome_row(*panels: str) -> str:
	"""Display labeled chromosome panels as one horizontal figure."""
	markup = '<div style="display: inline-flex; align-items: center; gap: 12px; '
	markup += 'max-width: 100%; overflow-x: auto; color: #000; background-color: #fff;">'
	markup += ''.join(panels) + '</div>'
	return markup


def format_gamete_choice(label: str, chromosomes: list[str]) -> str:
	"""Group chromosomes inside one rounded frame, with a label when supplied."""
	table = '<table style="border-collapse: separate; border-spacing: 0; border: 1px solid #adb5bd; '
	table += 'border-radius: 8px; color: #000; background-color: #fff;">'
	for content in ([label, *chromosomes] if label else chromosomes):
		table += f'<tr><td style="border: 0; padding: 4px 8px;">{content}</td></tr>'
	return table + '</table>'


def _sequence_label(sequence: str, gene_width: int = 18) -> str:
	label = '<span style="font-family: monospace; font-size: 15px; white-space: nowrap;">'
	for gene in sequence:
		label += f'<span style="display: inline-block; width: {gene_width}px;">{html.escape(gene)} </span>'
	return label + '</span>'


def _diagram_text(text: str) -> str:
	"""Keep feature names available to readers and image alt extraction without painting them."""
	markup = '<span style="position: absolute; width: 1px; height: 1px; padding: 0; '
	markup += 'overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap;">'
	return markup + html.escape(text) + '</span>'


def draw_labeled_chromosome(p_sequence: str, p_color: str,
		q_genes: tuple[tuple[str, str], ...], junctions: tuple[int, ...] = ()) -> str:
	"""Draw a blank centromere and joins at the given q-arm boundaries."""
	gene_width = 12
	segments: list[tuple[str, str]] = []
	for index, (gene, color) in enumerate(q_genes):
		if segments and segments[-1][1] == color and index not in junctions:
			segments[-1] = (segments[-1][0] + gene, color)
		else:
			segments.append((gene, color))
	widths = [8, len(p_sequence) * gene_width + 8, DEFAULT_CENTROMERE_WIDTH]
	description = [*p_sequence, 'centromere']
	cells = [draw_arm('#888', 'left', textured=False),
		draw_arm(p_color, 'middle', _sequence_label(p_sequence, gene_width)),
		draw_centromere(p_color, segments[0][1], DEFAULT_CENTROMERE_WIDTH, _diagram_text(' centromere '))]
	for index, (sequence, color) in enumerate(segments):
		widths.append(len(sequence) * gene_width + 8)
		description.extend(sequence)
		label = _sequence_label(sequence, gene_width)
		mark_junction = index < len(segments) - 1
		if mark_junction:
			label += _diagram_text(' break ')
			description.append('break')
		cells.append(draw_arm(color, 'middle', label, mark_junction=mark_junction))
	widths.append(8)
	cells.append(draw_arm('#888', 'right', textured=False))
	return chromosome_table(tuple(widths), tuple(cells), ' '.join(description), has_centromere=True)


def draw_inversion_chromatid(markers: tuple[tuple[str, str, int], ...],
		breakpoints: tuple[int, ...] = (), *, crossover_gap: int | None = None) -> str:
	"""Draw colored, directional loci and describe the crossover gap when supplied.

	A blank marker represents a centromere.
	"""
	widths = [INVERSION_TELOMERE_WIDTH]
	cells = [draw_arm('#888', 'left', textured=False)]
	description: list[str] = []
	for index, (marker, color, direction) in enumerate(markers, start=1):
		if marker:
			label = _sequence_label(marker)
			widths.append(INVERSION_LOCUS_WIDTH)
			if index in breakpoints:
				label += _diagram_text(' breakpoint ')
			if index == crossover_gap:
				label += _diagram_text(' crossover ')
			cells.append(draw_arm(color, 'middle', label, mark_junction=index in breakpoints,
				chevron_direction=direction))
			description.append(marker)
		else:
			widths.append(DEFAULT_CENTROMERE_WIDTH)
			cells.append(draw_centromere(color, color, DEFAULT_CENTROMERE_WIDTH,
				_diagram_text(' centromere ')))
			description.append('centromere')
		if index in breakpoints:
			description.append('breakpoint')
		if index == crossover_gap:
			description.append('crossover')
	widths.append(INVERSION_TELOMERE_WIDTH)
	cells.append(draw_arm('#888', 'right', textured=False))
	return chromosome_table(tuple(widths), tuple(cells), ' '.join(description),
		has_centromere=any(not marker for marker, _, _ in markers), fixed_width=True)


def draw_inversion_pair(standard: tuple[tuple[str, str, int], ...], inverted: tuple[tuple[str, str, int], ...],
		inverted_breakpoints: tuple[int, ...], crossover_gaps: tuple[int, int], *,
		upper_breakpoints: tuple[int, ...] = ()) -> str:
	"""Align both crossover gaps on one vertical axis and place an X between the rods."""
	standard_gap, inverted_gap = crossover_gaps
	standard_x = INVERSION_TELOMERE_WIDTH + sum(
		INVERSION_LOCUS_WIDTH if marker else DEFAULT_CENTROMERE_WIDTH for marker, _, _ in standard[:standard_gap])
	inverted_x = INVERSION_TELOMERE_WIDTH + sum(
		INVERSION_LOCUS_WIDTH if marker else DEFAULT_CENTROMERE_WIDTH for marker, _, _ in inverted[:inverted_gap])
	axis = max(standard_x, inverted_x)
	upper = draw_inversion_chromatid(standard, upper_breakpoints, crossover_gap=standard_gap)
	lower = draw_inversion_chromatid(inverted, inverted_breakpoints, crossover_gap=inverted_gap)
	markup = '<div style="overflow-x: auto;"><table role="presentation" '
	markup += 'style="border-collapse: separate; border-spacing: 0; border: 0; background-color: #fff;">'
	markup += f'<tr><td style="padding: 0 0 0 {axis - standard_x}px;">{upper}</td></tr>'
	markup += f'<tr><td style="padding: 0 0 0 {axis - 9}px;">'
	markup += '<span aria-hidden="true" style="display: block; width: 18px; text-align: center; '
	markup += 'font: bold 24px/18px Arial, sans-serif; color: #111; '
	markup += 'transform: scale(0.9, 2.2);">&times;</span></td></tr>'
	markup += f'<tr><td style="padding: 0 0 0 {axis - inverted_x}px;">{lower}</td></tr></table></div>'
	return markup


def draw_sequence_chromosome(left_sequence: str, right_sequence: str, left_color: str,
		right_color: str, *, source: bool = False, telomeres: tuple[str, str] = ('left', 'right')) -> str:
	"""Draw gene sequences and gray telomeres, with an optional break arrow."""
	widths: list[int] = []
	cells: list[str] = []
	break_offset = 0
	for index, (sequence, color, telomere) in enumerate(zip(
		(left_sequence, right_sequence), (left_color, right_color), telomeres)):
		label = _sequence_label(sequence)
		outer_edge = 'left' if index == 0 else 'right'
		cap_is_outer = telomere == outer_edge
		arm_edge = 'middle' if cap_is_outer else outer_edge
		cap_edge = outer_edge if cap_is_outer else 'middle'
		arm = draw_arm(color, arm_edge, label, mark_junction=index == 0 and telomere == 'left')
		cap = draw_arm('#888', cap_edge, textured=False, mark_junction=index == 0 and telomere == 'right')
		arm_width = len(sequence) * 18 + 2 + (0 if cap_is_outer else 2)
		cap_width = 6 + (2 if cap_is_outer else 0)
		if telomere == 'left':
			widths.extend((cap_width, arm_width))
			cells.extend((cap, arm))
		else:
			widths.extend((arm_width, cap_width))
			cells.extend((arm, cap))
		if index == 0:
			break_offset = arm_width + cap_width
	table = chromosome_table(tuple(widths), tuple(cells))
	if source:
		arrow = '<span aria-hidden="true" style="position: absolute; top: 0; '
		arrow += f'left: {break_offset}px; transform: translateX(-50%); '
		arrow += 'font-size: 18px; line-height: 18px; color: #555;">&darr;</span>'
		wrapper = '<div style="display: inline-block; position: relative; padding-top: 18px; '
		wrapper += 'color: #000; background-color: #fff;">'
		table = wrapper + arrow + table + '</div>'
	return table
