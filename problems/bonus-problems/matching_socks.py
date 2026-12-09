#!/usr/bin/env python3
"""Generate a guaranteed matching-pair sock puzzle using the pigeonhole principle."""

# Standard Library
import random
import argparse

# local repo modules
import bptools


#============================================
def make_scenario() -> tuple:
	colors = random.sample(('black', 'blue', 'red', 'green', 'white'), random.randint(3, 5))
	counts = [random.randint(6, 15) for _ in colors]
	listing = ', '.join(f'{count} {color}' for count, color in zip(counts, colors))
	answer = len(colors) + 1
	text = f'<p>A box contains {listing} socks. Without looking, what is the fewest '
	text += 'socks you must draw to guarantee two (2) socks of the same color?</p>'
	text += '<p>Enter a whole number, for example, "7".</p>'
	return text, answer


#============================================
def write_question(N: int, args: argparse.Namespace) -> object:
	text, answer = make_scenario()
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
