"""Proportional human chromosome drawings for translocation questions."""

import chromosome_lib.visuallib as visuallib


CHROMOSOME_LENGTHS = {
	1: (125, 124),
	2: (93, 149),
	3: (91, 107),
	4: (50, 140),
	5: (48, 133),
	6: (61, 110),
	7: (60, 99),
	8: (46, 101),
	9: (49, 92),
	10: (40, 95),
	11: (54, 81),
	12: (36, 98),
	13: (18, 97),
	14: (17, 90),
	15: (19, 84),
	16: (37, 54),
	17: (24, 57),
	18: (17, 61),
	19: (27, 33),
	20: (28, 36),
	21: (13, 35),
	22: (15, 37),
}
ACROCENTRIC_CHROMOSOMES = [13, 14, 15, 21, 22]


def draw_meiosis_chromosome(chromosome1: int, color: str = 'red', scale: float = 2.4,
		centromere_width: int = visuallib.DEFAULT_CENTROMERE_WIDTH) -> str:
	distance = CHROMOSOME_LENGTHS[chromosome1]
	arm_color = visuallib.COLOR_SCALES[color][2]
	widths = (distance[0] * scale - centromere_width / 2, centromere_width,
		distance[1] * scale - centromere_width / 2)
	cells = (
		visuallib.draw_arm(arm_color, 'left'),
		visuallib.draw_centromere(arm_color, arm_color, centromere_width, chromosome1),
		visuallib.draw_arm(arm_color, 'right'),
	)
	return visuallib.chromosome_table(widths, cells, has_centromere=True)


def draw_translocated_chromosome(chromosome1: int, chromosome2: int,
		color1: str = 'red', color2: str = 'blue', scale_main: float = 2.4,
		scale_trans: float = 1.2,
		centromere_width: int = visuallib.DEFAULT_CENTROMERE_WIDTH) -> str:
	distance1 = CHROMOSOME_LENGTHS[chromosome1]
	distance2 = CHROMOSOME_LENGTHS[chromosome2]
	arm_color1 = visuallib.COLOR_SCALES[color1][2]
	arm_color2 = visuallib.COLOR_SCALES[color2][2]
	widths = (distance1[0] * scale_main - centromere_width / 2, centromere_width,
		distance1[1] * scale_trans - centromere_width / 4,
		distance2[1] * scale_trans - centromere_width / 4)
	cells = (
		visuallib.draw_arm(arm_color1, 'left'),
		visuallib.draw_centromere(arm_color1, arm_color1, centromere_width, chromosome1),
		visuallib.draw_arm(arm_color1, 'junction'),
		visuallib.draw_arm(arm_color2, 'right'),
	)
	return visuallib.chromosome_table(widths, cells, has_centromere=True)


def draw_robertsonian_chromosome(chromosome1: int, chromosome2: int,
		color1: str = 'coral', color2: str = 'deepskyblue', scale: float = 3,
		centromere_width: int = visuallib.DEFAULT_CENTROMERE_WIDTH) -> str:
	distance1 = CHROMOSOME_LENGTHS[chromosome1]
	distance2 = CHROMOSOME_LENGTHS[chromosome2]
	widths = (distance1[1] * scale - centromere_width / 2, centromere_width,
		distance2[1] * scale - centromere_width / 2)
	cells = (
		visuallib.draw_arm(color1, 'left', f'{chromosome1}q'),
		visuallib.draw_centromere(color1, color2, centromere_width),
		visuallib.draw_arm(color2, 'right', f'{chromosome2}q'),
	)
	return visuallib.chromosome_table(widths, cells, has_centromere=True)


def draw_robertsonian_single_chromosome(chromosome1: int, color: str = 'coral',
		scale: float = 3,
		centromere_width: int = visuallib.DEFAULT_CENTROMERE_WIDTH) -> str:
	distance = CHROMOSOME_LENGTHS[chromosome1]
	widths = (distance[0] * scale - centromere_width / 2, centromere_width,
		distance[1] * scale - centromere_width / 2)
	cells = (
		visuallib.draw_arm(color, 'left', f'{chromosome1}p'),
		visuallib.draw_centromere(color, color, centromere_width),
		visuallib.draw_arm(color, 'right', f'{chromosome1}q'),
	)
	return visuallib.chromosome_table(widths, cells, has_centromere=True)
