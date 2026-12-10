#!/usr/bin/env python3
"""Generate short-answer procedural puzzles, emphasizing pigeonhole-style insights."""

# Standard Library
import argparse
import base64
import math
import random

# Local Repo Modules
import bptools


COLORS = ('black', 'blue', 'red', 'green', 'white')
PACK_SETS = ((6, 9, 20), (4, 7, 9), (5, 8, 12), (6, 10, 15), (7, 9, 12), (5, 7, 11))


#============================================
def sock_pairs() -> tuple:
	"""Avoid the requested number of pairs by keeping one odd sock per color."""
	colors = random.sample(COLORS, random.randint(3, 5))
	pairs = random.randint(3, 5)
	listing = ', '.join(f'20 {color}' for color in colors)
	text = f'<p>A dark drawer contains {listing} socks. Every sock fits either foot. '
	text += 'You draw socks without looking and without replacement. '
	text += f'What is the minimum number of socks needed to guarantee <strong>{pairs} matching pairs</strong>? '
	text += 'The two socks in a pair must have the same color; different pairs may have different colors. '
	text += 'No sock may be used in two pairs.</p>'
	answer = 2 * (pairs - 1) + len(colors) + 1
	return text, answer


#============================================
def matching_gloves() -> tuple:
	"""A no-pair draw can contain every glove of the more numerous hand in each color."""
	colors = random.sample(COLORS, random.randint(2, 3))
	pairs = random.randint(2, 3)
	counts = [(random.randint(4, 10), random.randint(4, 10)) for color in colors]
	listing = '; '.join(f'{left} left and {right} right {color} gloves'
		for color, (left, right) in zip(colors, counts))
	text = f'<p>A drawer contains {listing}. You draw without replacement, '
	text += 'without seeing colors or checking handedness. '
	text += f'What is the minimum number of gloves needed to guarantee <strong>{pairs} wearable pairs</strong>? '
	text += 'A pair needs a left and a right glove of the same color. '
	text += 'Pairs may have different colors; no glove may be reused.</p>'
	answer = sum(max(left, right) for left, right in counts) + pairs
	return text, answer


#============================================
def sum_cards() -> tuple:
	"""Complementary pairs leave one singleton at half the target sum."""
	half = random.randint(8, 24)
	limit = 2 * half + 1
	target = limit + 1
	art_path = bptools.get_repo_data_path('numbered_card_bag.svg')
	with open(art_path, 'rb') as art_file:
		encoded = base64.b64encode(art_file.read()).decode('ascii')
	text = f'<p><img src="data:image/svg+xml;base64,{encoded}" alt=""/></p>'
	text += f'<p>A bag contains one card for each whole number from 1 through {limit}. '
	text += 'You draw without replacement. What is the minimum number of cards needed to '
	text += f'guarantee two drawn numbers that add to {target}?</p>'
	answer = half + 2
	return text, answer


#============================================
def divisor_cards() -> tuple:
	"""Group integers by their odd part; the upper half is a maximum safe selection."""
	limit = random.randint(12, 60)
	text = f'<p>A bag contains one card for each whole number from 1 through {limit}. '
	text += 'You draw without replacement. What is the minimum number of cards needed to '
	text += 'guarantee that one drawn number is a <strong>whole-number multiple</strong> '
	text += 'of another drawn number?</p>'
	answer = (limit + 1) // 2 + 1
	return text, answer


#============================================
def largest_impossible_order(packs: tuple) -> int:
	"""Stop after a full smallest-pack run is reachable; all larger totals then follow."""
	if not packs or min(packs) < 1 or math.gcd(*packs) != 1:
		raise ValueError('Pack sizes must be positive and have greatest common divisor 1')
	reachable = [True]
	consecutive = 0
	answer = 0
	while consecutive < min(packs):
		total = len(reachable)
		possible = any(total >= pack and reachable[total - pack] for pack in packs)
		reachable.append(possible)
		if possible:
			consecutive += 1
		else:
			answer = total
			consecutive = 0
	return answer


#============================================
def nugget_orders() -> tuple:
	"""Use three pack sizes, including the classic 6/9/20 case."""
	packs = random.choice(PACK_SETS)
	listing = ', '.join(str(pack) for pack in packs[:-1]) + f' and {packs[-1]}'
	text = f'<p>A shop sells chicken nuggets only in packs of {listing}, with unlimited packs available. '
	text += 'What is the <strong>largest</strong> number of nuggets you cannot buy exactly '
	text += 'by combining whole packs?</p>'
	answer = largest_impossible_order(packs)
	return text, answer


#============================================
def river_crossing() -> tuple:
	"""Ask for a short crossing count, not a written proof or a long procedure."""
	if random.choice((True, False)):
		text = '<p>A farmer must ferry a fox, a chicken and a bag of grain across a river. '
		text += 'The boat holds the farmer and at most one item; the farmer may row alone. '
		text += 'The fox cannot be left with the chicken, or the chicken with the grain, '
		text += 'on a shore without the farmer. '
		answer = 7
	else:
		chickens = random.randint(3, 5)
		text = f'<p>A farmer must ferry a fox and {chickens} chickens across a river. '
		text += 'The boat holds the farmer and at most two animals; the farmer may row alone. '
		text += 'The fox cannot be left with any chicken on a shore without the farmer. '
		text += 'The chickens may be left together. '
		# Shuttle the fox back, leaving a chicken across; repeat until the last outward trip.
		answer = 2 * chickens - 1
	text += 'What is the minimum number of <strong>one-way boat crossings</strong> '
	text += 'needed to move everyone and everything across? Count return trips too.</p>'
	return text, answer


#============================================
def write_question(N: int, args: argparse.Namespace) -> object:
	"""Draw a fresh family and scenario, then emit one exact numeric short answer."""
	generator = random.choice((sock_pairs, matching_gloves, sum_cards,
		divisor_cards, nugget_orders, river_crossing))
	text, answer = generator()
	item = bptools.formatBB_NUM_Question(N, text, answer, 0, tol_message=False)
	return item


#============================================
def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	args = parser.parse_args()
	return args


#============================================
def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile('NUM')
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
