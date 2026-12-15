#!/usr/bin/env python3
"""Draw an open-ended riddle from the dedicated YAML bank."""

# Standard Library
import html
import base64
import random
import pathlib
import argparse
import textwrap
import xml.etree.ElementTree

# local repo modules
import bptools


BANK_FILE = pathlib.Path(bptools.get_repo_data_path('riddle_bank.yml'))
ART_FILE = pathlib.Path(bptools.get_repo_data_path('riddle_train.svg'))
SVG_NAMESPACE = 'http://www.w3.org/2000/svg'


#============================================
def render_riddle_svg(question: str) -> str:
	"""Set the YAML riddle as editable speech, preserving verse and growing the bubble."""
	lines = []
	for verse_line in question.split('\n'):
		lines.extend(textwrap.wrap(verse_line, width=46, break_on_hyphens=False) or [''])
	bubble_height = max(112, 30 + 24 * len(lines))
	bottom = 8 + bubble_height
	xml.etree.ElementTree.register_namespace('', SVG_NAMESPACE)
	root, elements = xml.etree.ElementTree.XMLID(ART_FILE.read_text())
	height = max(int(root.attrib['height'].removesuffix('px')), bottom + 8)
	root.set('height', f'{height}px')
	root.set('viewBox', f'0 0 780 {height}')
	elements['background'].set('height', str(height))
	elements['train-description'].text = 'A sinister bottle-green steam locomotive asks: ' + question
	elements['speech-bubble'].set('d', f'M220 8 H752 Q774 8 774 30 V{bottom - 22} '
		f'Q774 {bottom} 752 {bottom} H220 Q198 {bottom} 198 {bottom - 22} '
		'V94 L151 97 L198 62 V30 Q198 8 220 8 Z')
	text_group = elements['riddle-text']
	for child in list(text_group):
		text_group.remove(child)
	first_baseline = 8 + (bubble_height - 24 * len(lines)) // 2 + 18
	for index, line in enumerate(lines):
		label = xml.etree.ElementTree.SubElement(text_group, f'{{{SVG_NAMESPACE}}}text',
			{'x': '222', 'y': str(first_baseline + 24 * index)})
		label.text = line
	return xml.etree.ElementTree.tostring(root, encoding='unicode')


#============================================
def write_question(N: int, args: argparse.Namespace) -> object:
	bank = bptools.readYamlFile(str(BANK_FILE))['riddles']
	if not bank:
		raise ValueError('The riddle bank must contain at least one riddle')
	riddle = random.choice(bank)
	question = riddle['question'].strip()
	svg = render_riddle_svg(question)
	encoded = base64.b64encode(svg.encode('utf-8')).decode('ascii')
	text = f'<p><img src="data:image/svg+xml;base64,{encoded}" '
	text += f'alt="{html.escape(question, quote=True)}"/></p>'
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
