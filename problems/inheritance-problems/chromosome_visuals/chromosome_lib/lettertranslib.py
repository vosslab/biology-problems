"""Fragment model and scenario rules for letter translocation questions."""

import argparse
import random

import bptools


CHARACTERS = 'ABCDEFGHIJKLMOPQRSTUVWXYZ'
SEGMENT_COLORS = ('DarkRed', 'OrangeRed', 'DarkBlue', 'DarkGreen')


class Fragment:
	"""A contiguous chromosome fragment with a telomere and one break end."""

	def __init__(self, sequence: str, telomere: str, break_point: str,
			rgb_color: str = 'black') -> None:
		if not isinstance(sequence, str):
			raise ValueError('Sequence must be a string')
		if len(sequence) < 3:
			raise ValueError('Sequence length must be at least 3')
		self.sequence = min(sequence, sequence[::-1])
		if self.sequence not in CHARACTERS:
			raise ValueError('Sequence must be a contiguous A..Z substring')
		ends = (self.sequence[0], self.sequence[-1])
		if telomere == break_point:
			raise ValueError('Telomere and break point must be different')
		if len(telomere) != 1 or telomere not in ends:
			raise ValueError('Telomere must be one of the end letters')
		if len(break_point) != 1 or break_point not in ends:
			raise ValueError('Break point must be one of the end letters')
		self.telomere = telomere
		self.break_point = break_point
		self.rgb_color = rgb_color

	def oriented_sequence(self, telomere_first: bool) -> str:
		"""Return the fragment sequence with its telomere on the requested side."""
		if telomere_first == (self.sequence[-1] == self.telomere):
			oriented = self.sequence[::-1]
		else:
			oriented = self.sequence
		return oriented

	def __lt__(self, other: object) -> bool:
		if not isinstance(other, Fragment):
			return NotImplemented
		return self.sequence[0] < other.sequence[0]

	def __hash__(self) -> int:
		return hash((self.sequence, self.telomere, self.break_point))

	def __eq__(self, other: object) -> bool:
		if not isinstance(other, Fragment):
			return False
		return (self.sequence, self.telomere, self.break_point) == (
			other.sequence, other.telomere, other.break_point)


class Chromosome:
	"""Two joined, nonoverlapping fragments."""

	def __init__(self, fragment_A: Fragment, fragment_B: Fragment,
			telomere_A_improper: bool = False, telomere_B_improper: bool = False) -> None:
		if fragment_A == fragment_B:
			raise ValueError('Fragments cannot be the same')
		if set(fragment_A.sequence) & set(fragment_B.sequence):
			raise ValueError('Fragments cannot overlap')
		if fragment_A < fragment_B:
			self.fragment1 = fragment_A
			self.telomere1_improper = telomere_A_improper
			self.fragment2 = fragment_B
			self.telomere2_improper = telomere_B_improper
		else:
			self.fragment1 = fragment_B
			self.telomere1_improper = telomere_B_improper
			self.fragment2 = fragment_A
			self.telomere2_improper = telomere_A_improper

	def oriented_fragments(self) -> tuple[tuple[Fragment, bool], tuple[Fragment, bool]]:
		"""Return fragments with the telomere orientation used by each renderer."""
		fragments = (
			(self.fragment1, not self.telomere1_improper),
			(self.fragment2, self.telomere2_improper),
		)
		return fragments

	def break_genes(self) -> tuple[str, str]:
		"""Return the two genes at this chromosome's break."""
		first = self.fragment1.telomere if self.telomere1_improper else self.fragment1.break_point
		second = self.fragment2.telomere if self.telomere2_improper else self.fragment2.break_point
		return first, second


def validate_dimensions(min_chromosome_size: int, min_fragment_size: int) -> None:
	"""Validate the dimensions supported by the shared fragment model."""
	if min_fragment_size < 3:
		raise ValueError('Use at least 3 genes per fragment.')
	if min_chromosome_size > 9:
		raise ValueError('The chromosome minimum must be at most 9 genes.')
	if min_chromosome_size < 2 * min_fragment_size:
		raise ValueError(
			f'Chromosome minimum {min_chromosome_size} must be at least twice the fragment '
			f'minimum {min_fragment_size}.')


def _allocate(balls: int, buckets: int) -> list[int]:
	"""Allocate slack letters independently among placement and length buckets."""
	counts = [0] * buckets
	for index in random.choices(range(buckets), k=balls):
		counts[index] += 1
	return counts


def make_chromosomes(min_chromosome_size: int,
		min_fragment_size: int) -> tuple[Chromosome, Chromosome]:
	"""Create two nonoverlapping chromosomes with one valid break in each."""
	validate_dimensions(min_chromosome_size, min_fragment_size)
	free = len(CHARACTERS) - 2 * min_chromosome_size - 1
	left_pad, extra1, gap_extra, extra2, _ = _allocate(free, 5)
	length1 = min_chromosome_size + extra1
	length2 = min_chromosome_size + extra2
	start2 = left_pad + length1 + 1 + gap_extra
	sequence1 = CHARACTERS[left_pad:left_pad + length1]
	sequence2 = CHARACTERS[start2:start2 + length2]
	cut1 = random.randint(min_fragment_size, length1 - min_fragment_size)
	cut2 = random.randint(min_fragment_size, length2 - min_fragment_size)
	first_left, first_right = sequence1[:cut1], sequence1[cut1:]
	second_left, second_right = sequence2[:cut2], sequence2[cut2:]
	chromosome1 = Chromosome(
		Fragment(first_left, first_left[0], first_left[-1], SEGMENT_COLORS[0]),
		Fragment(first_right, first_right[-1], first_right[0], SEGMENT_COLORS[1]),
	)
	chromosome2 = Chromosome(
		Fragment(second_left, second_left[0], second_left[-1], SEGMENT_COLORS[2]),
		Fragment(second_right, second_right[-1], second_right[0], SEGMENT_COLORS[3]),
	)
	return chromosome1, chromosome2


def make_possible_translocations(chromosome1: Chromosome,
		chromosome2: Chromosome) -> list[Chromosome]:
	"""Join each fragment from the first source to each fragment from the second source."""
	products = []
	for first_fragment in (chromosome1.fragment1, chromosome1.fragment2):
		for second_fragment in (chromosome2.fragment1, chromosome2.fragment2):
			products.append(Chromosome(first_fragment, second_fragment))
	return products


def make_choices(chromosome1: Chromosome,
		chromosome2: Chromosome, num_choices: int = 5) -> tuple[list[Chromosome], Chromosome]:
	"""Return one orientation error and a sample of valid products."""
	products = make_possible_translocations(chromosome1, chromosome2)
	choices = random.sample(products, num_choices - 1)
	valid_product = random.choice(choices)
	first_reversed, second_reversed = random.choice(((False, True), (True, False), (True, True)))
	answer = Chromosome(valid_product.fragment1, valid_product.fragment2,
		telomere_A_improper=first_reversed, telomere_B_improper=second_reversed)
	choices.append(answer)
	random.shuffle(choices)
	return choices, answer


def parse_arguments() -> argparse.Namespace:
	"""Parse the common letter-translocation choice and size controls."""
	parser = bptools.make_arg_parser(description='Generate letter translocation questions.')
	bptools.add_choice_args(parser, default=5)
	parser.add_argument('-n', '--min-size', '--min-chromosome-size', type=int, default=7, metavar='N',
		dest='min_chromosome_size', help='Minimum genes per chromosome (default: 7, maximum: 9).')
	parser.add_argument('-f', '--min-fragment-size', type=int, default=3, metavar='N',
		dest='min_fragment_size', help='Minimum genes per fragment (default: 3). A chromosome '
			'must fit two fragments at these minima.')
	args = parser.parse_args()
	if not 2 <= args.num_choices <= 5:
		parser.error('--num-choices must be between 2 and 5')
	try:
		validate_dimensions(args.min_chromosome_size, args.min_fragment_size)
	except ValueError as error:
		parser.error(str(error))
	return args
