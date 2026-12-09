#!/usr/bin/env python3
"""Draw an open-ended riddle from the dedicated YAML bank."""

# Standard Library
import html
import random
import pathlib
import argparse

# local repo modules
import bptools


BANK_FILE = pathlib.Path(__file__).with_name('riddle_bank.yml')


#============================================
def write_question(N: int, args: argparse.Namespace) -> object:
	bank = bptools.readYamlFile(str(BANK_FILE))['riddles']
	if not bank:
		raise ValueError('The riddle bank must contain at least one riddle')
	riddle = random.choice(bank)
	# Riddle text is plain text; preserve verse lines without interpreting them as HTML.
	question = html.escape(riddle['question'].strip()).replace('\n', '<br/>')
	text = f'<p>{question}</p><p>Enter the object or objects, for example, "a chair".</p>'
	item = bptools.formatBB_FIB_Question(N, text, riddle['answers'])
	return item


#============================================
def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	args = parser.parse_args()
	return args


#============================================
def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile('FIB')
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
