"""Notation helpers for the cytogenetics question generators."""

import html
import re

AUTOSOMES = tuple(str(n) for n in range(1, 23))
CHROMOSOMES = ("X", "Y") + AUTOSOMES
ARMS = {"p": "short", "q": "long"}
SEX_COMPLEMENTS = ("XX", "XY")
ACROCENTRIC_AUTOSOMES = ("13", "14", "15", "21", "22")
STRUCTURAL_EVENTS = {
	"del": "a deletion",
	"dup": "a duplication",
	"inv": "an inversion",
	"t": "a reciprocal translocation",
	"rob": "a Robertsonian translocation",
}

# Extra dark shades of the Lecture 10 and chromosome alteration hues.
CHROMOSOME_COLOR = "#660000"
ARM_COLOR = "#662500"
REGION_COLOR = "#004F00"
BAND_COLOR = "#001966"
SUBBAND_COLOR = "#460A5C"
REFERENCE_COLOR = "#666666"
SAMPLE_COUNT_COLOR = "#004D3E"
COPY_CHANGE_COLORS = {"+": BAND_COLOR, "-": CHROMOSOME_COLOR}
ALTERATION_COLORS = {
	"deletion": "#660033",
	"duplication": REGION_COLOR,
	"inversion": "#603C00",
	"translocation": "#003366",
}

Cytoband = tuple[int, int, str]
CellLine = tuple[int, str, tuple[str, ...], int | None]


def band_to_text(chromosome: str, arm: str, band: Cytoband) -> str:
	region, band_number, subband = band
	notation = f"{chromosome}{arm}{region}{band_number}"
	if subband:
		notation += f".{subband}"
	return notation


def parse_band(notation: str) -> tuple[str, str, Cytoband]:
	match = re.fullmatch(r"([0-9]+|X|Y)([pq])([1-9])([0-9])(?:\.([1-9][0-9]*))?", notation)
	if match is None or match[1] not in CHROMOSOMES:
		raise ValueError(f"Invalid cytoband: {notation}")
	chromosome, arm, region, band, subband = match.groups()
	return chromosome, arm, (int(region), int(band), subband or "")


def color_text(value: str | int, color: str) -> str:
	return f'<span style="color: {color};">{html.escape(str(value))}</span>'


def gamete_count_html(count: int, haploid: int, *, with_unit: bool = False) -> str:
	label = f"{count} chromosomes" if with_unit else str(count)
	if count == haploid:
		return color_text(label, REFERENCE_COLOR)
	sign = "+" if count > haploid else "-"
	return color_text(label, COPY_CHANGE_COLORS[sign])


def _monospace(markup: str) -> str:
	return f'<span style="font-family: monospace;"><strong>{markup}</strong></span>'


def band_html(notation: str, *, compare: bool = False) -> str:
	chromosome, arm, (region, band, subband) = parse_band(notation)
	if not compare:
		# Keep the digits together when the question tests how to split them.
		prefix = color_text(chromosome, CHROMOSOME_COLOR) + color_text(arm, ARM_COLOR)
		return _monospace(prefix + notation[len(chromosome) + 1:])
	parts = [color_text(chromosome + arm, REFERENCE_COLOR),
		color_text(region, REGION_COLOR), color_text(band, BAND_COLOR)]
	if subband:
		parts.append(color_text(f".{subband}", SUBBAND_COLOR))
	return _monospace("".join(parts))


def karyotype_html(notation: str) -> str:
	"""Mark fields while retaining the written order and spelling of every cell line."""
	markup = re.sub(r"([0-9]+)(\s*,\s*)([XY]+)",
		lambda match: color_text(match[1], CHROMOSOME_COLOR) + match[2] + color_text(match[3], ARM_COLOR),
		html.escape(notation))
	markup = re.sub(r"([+-])(?:[0-9]+|[XY])",
		lambda match: color_text(match[0], COPY_CHANGE_COLORS[match[1]]), markup)
	markup = re.sub(r"\[([0-9]+)\]", lambda match: f"[{color_text(match[1], SAMPLE_COUNT_COLOR)}]", markup)
	return _monospace(markup)


def karyotype_text(count: int, complement: str, *events: str) -> str:
	return ",".join((str(count), complement, *events))


def sex_chromosome_description(complement: str, *, styled: bool = False) -> str:
	parts = []
	for chromosome in ("X", "Y"):
		copies = complement.count(chromosome)
		if not copies:
			continue
		quantity = {1: "one", 2: "two", 3: "three"}.get(copies, str(copies))
		unit = "chromosome" if copies == 1 else "chromosomes"
		label = f"{quantity} {chromosome} {unit}"
		if styled:
			label = color_text(label, ARM_COLOR)
		parts.append(label)
	return " and ".join(parts)


def structural_event(code: str, chromosomes: tuple[str, ...], breakpoints: tuple[str, ...]) -> str:
	chromosome_text = ";".join(chromosomes)
	separator = ";" if len(chromosomes) > 1 else ""
	breakpoint_text = separator.join(breakpoints)
	return f"{code}({chromosome_text})({breakpoint_text})"


def _pter_to_qter(breakpoints: tuple[str, ...]) -> tuple[str, ...]:
	p_breaks = sorted((band for band in breakpoints if band.startswith("p")), reverse=True)
	q_breaks = sorted(band for band in breakpoints if band.startswith("q"))
	return tuple(p_breaks + q_breaks)


def parse_structural_event(event: str) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
	match = re.fullmatch(r"(del|dup|inv|t|rob)\(([^()]+)\)\(([^()]+)\)", event)
	if match is None:
		raise ValueError(f"Unsupported structural notation: {event}")
	code, chromosome_text, locations = match.groups()
	chromosomes = tuple(chromosome_text.split(";"))
	if code in ("t", "rob"):
		breakpoints = tuple(locations.split(";"))
		expected = 2
	else:
		breakpoints = tuple(re.findall(r"[pq][0-9]+(?:\.[0-9]+)?", locations))
		expected = 1
	allowed_counts = (1, 2) if code == "del" else (2,)
	if (len(chromosomes) != expected or any(chrom not in CHROMOSOMES for chrom in chromosomes)
			or len(breakpoints) not in allowed_counts
			or structural_event(code, chromosomes, breakpoints) != event):
		raise ValueError(f"Invalid structural notation: {event}")
	for chromosome, breakpoint in zip(chromosomes if expected == 2 else chromosomes * 2, breakpoints):
		parse_band(chromosome + breakpoint)
	if code in ("del", "inv") and breakpoints != _pter_to_qter(breakpoints):
		raise ValueError(f"{code} breakpoints must be listed from pter to qter: {event}")
	if code == "rob" and (any(chrom not in ACROCENTRIC_AUTOSOMES for chrom in chromosomes)
			or any(band not in ("p10", "q10") for band in breakpoints)):
		raise ValueError(f"Robertsonian translocations require acrocentric chromosomes and whole arms: {event}")
	return code, chromosomes, breakpoints


def parse_karyotype(notation: str) -> list[CellLine]:
	"""Parse the karyotype forms used by the question bank, including mosaic cell counts."""
	cells = []
	for raw_line in notation.strip().removeprefix("mos ").split("/"):
		count_match = re.search(r"\[([0-9]+)\]\s*$", raw_line)
		cell_count = int(count_match[1]) if count_match else None
		line = raw_line[:count_match.start()] if count_match else raw_line
		fields = [field.strip() for field in line.split(",")]
		if len(fields) < 2 or not fields[0].isdigit() or not re.fullmatch(r"X+Y*|Y", fields[1]):
			raise ValueError(f"Invalid karyotype line: {raw_line}")
		count, complement, *events = fields
		normalized = []
		for event in events:
			if event[:1] in ("+", "-") and event[1:] in CHROMOSOMES:
				normalized.append((CHROMOSOMES.index(event[1:]), event))
				continue
			code, chromosomes, breakpoints = parse_structural_event(event)
			if code in ("t", "rob"):
				pairs = sorted(zip(chromosomes, breakpoints), key=lambda pair: CHROMOSOMES.index(pair[0]))
				chromosomes = tuple(chrom for chrom, _ in pairs)
				breakpoints = tuple(band for _, band in pairs)
			normalized.append((CHROMOSOMES.index(chromosomes[0]), structural_event(code, chromosomes, breakpoints)))
		ordered_events = tuple(event for _, event in sorted(normalized))
		cells.append((int(count), complement, ordered_events, cell_count))
	return cells


def _mosaic_line_order(cell: CellLine) -> tuple[bool, int]:
	count, complement, events, samples = cell
	return count == 46 and complement in SEX_COMPLEMENTS and not events, -(samples or 0)


def format_karyotype(cells: list[CellLine]) -> str:
	"""Write the bank's conventional karyotypes and constitutional mosaics."""
	lines = []
	# shortcut: preserve ties, apply the ISCN tie rules if tied abnormal lines enter the bank.
	for count, complement, events, samples in sorted(cells, key=_mosaic_line_order):
		line = karyotype_text(count, complement, *events)
		lines.append(line if samples is None else f"{line}[{samples}]")
	return "mos " + "/".join(lines) if len(lines) > 1 else lines[0]


def describe_event(event: str) -> str:
	if event[:1] in ("+", "-"):
		change = "an extra" if event[0] == "+" else "one missing"
		return f"{change} chromosome {event[1:]}"
	code, chromosomes, breakpoints = parse_structural_event(event)
	name = STRUCTURAL_EVENTS[code]
	if code == "rob" and breakpoints == ("q10", "q10"):
		return f"{name} joining the long arms of chromosomes {chromosomes[0]} and {chromosomes[1]}"
	if code in ("t", "rob"):
		first, second = (chrom + band for chrom, band in zip(chromosomes, breakpoints))
		return f"{name} between {first} and {second}"
	first, *remaining = (chromosomes[0] + band for band in _pter_to_qter(breakpoints))
	if not remaining:
		arm = ARMS[breakpoints[0][0]]
		return f"a terminal deletion from {first} to the end of the {arm} arm"
	second = remaining[0]
	if code == "del":
		location = f"within {first}" if first == second else f"from {first} to {second}"
		return f"an interstitial deletion {location}"
	if code == "dup":
		if first == second:
			return f"a tandem duplication within {first}"
		orientation = "original" if breakpoints == _pter_to_qter(breakpoints) else "reverse"
		return f"a tandem duplication from {first} to {second} in the {orientation} orientation"
	return f"{name} from {first} to {second}"


def event_description_html(event: str) -> str:
	description = describe_event(event)
	code, separator, _ = event.partition("(")
	if not separator:
		return html.escape(description)
	term = STRUCTURAL_EVENTS[code].split()[-1]
	return html.escape(description).replace(term, color_text(term, ALTERATION_COLORS[term]), 1)


def describe_karyotype(cells: list[CellLine], *, styled: bool = False) -> str:
	"""Describe observed chromosomes, retaining each mosaic line's count when present."""
	all_counted = all(cell[3] is not None for cell in cells)
	total = sum(cell[3] for cell in cells) if all_counted and len(cells) > 1 else None
	descriptions = []
	# In mosaics with counts, emphasize the sample sizes in the longer descriptions.
	style_fields = styled and total is None
	event_description = event_description_html if style_fields else describe_event
	for count, complement, events, cell_count in sorted(cells, key=lambda cell: (_mosaic_line_order(cell), *cell[:3])):
		details = [sex_chromosome_description(complement, styled=style_fields)]
		details.extend(event_description(event) for event in events)
		count_text = f"{count} chromosomes"
		if style_fields:
			count_text = color_text(count_text, CHROMOSOME_COLOR)
		description = f"{count_text} with " + ", plus ".join(details)
		if cell_count is not None:
			sample_text = f"{cell_count} of {total} cells" if total else f"{cell_count} cells"
			if styled:
				sample_text = color_text(sample_text, SAMPLE_COUNT_COLOR)
			description += f" ({sample_text})"
		descriptions.append(description)
	if len(descriptions) == 1:
		return descriptions[0]
	return "Mosaic cell lines: " + "; ".join(descriptions)
