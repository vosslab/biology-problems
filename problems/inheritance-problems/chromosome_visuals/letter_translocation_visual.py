#!/usr/bin/env python3
"""Identify an impossible reciprocal translocation product drawn as chromosome rods."""

import argparse
import random

import bptools
import chromosome_lib.lettertranslib as lettertranslib
import chromosome_lib.visuallib as visuallib


def draw_chromosome(chromosome: lettertranslib.Chromosome, *, source: bool = False) -> str:
	"""Render the model's fragment orientations and color identities as a chromosome rod."""
	(first_fragment, first_telomere), (second_fragment, second_telomere) = chromosome.oriented_fragments()
	left = first_fragment.oriented_sequence(first_telomere)
	right = second_fragment.oriented_sequence(second_telomere)
	telomeres = ('left' if first_telomere else 'right',
		'left' if second_telomere else 'right')
	diagram = visuallib.draw_sequence_chromosome(
		left, right, chromosome.fragment1.rgb_color, chromosome.fragment2.rgb_color,
		source=source, telomeres=telomeres)
	return diagram


def get_question_text(chromosome1: lettertranslib.Chromosome,
		chromosome2: lettertranslib.Chromosome) -> str:
	"""Present the source chromosomes and rule for reconnecting their broken ends."""
	question = ''
	for number, chromosome in enumerate((chromosome1, chromosome2), start=1):
		question += '<div style="color: #000; background-color: #fff; margin: 0 0 8px;">'
		question += f'<div style="font-size: 14px;">Chromosome {number}</div>'
		question += draw_chromosome(chromosome, source=True) + '</div>'
	question += '<p>Arrows mark the breaks and gray end caps mark the original telomeres. '
	question += 'The two nonhomologous chromosomes undergo a reciprocal translocation. '
	question += 'Only the broken ends reconnect, preserving gene order within each fragment.</p>'
	question += '<p>Which one of the following chromosome arrangements is '
	question += '<strong>NOT</strong> a possible product of this translocation?</p>'
	return question


def write_question(number: int, args: argparse.Namespace) -> object:
	chromosome1, chromosome2 = lettertranslib.make_chromosomes(
		args.min_chromosome_size, args.min_fragment_size)
	colors = bptools.default_color_wheel(4, my_color_wheel=bptools.light_color_wheel)
	random.shuffle(colors)
	fragments = (chromosome1.fragment1, chromosome1.fragment2,
		chromosome2.fragment1, chromosome2.fragment2)
	for fragment, color in zip(fragments, colors):
		fragment.rgb_color = f'#{color}'
	candidates, answer = lettertranslib.make_choices(chromosome1, chromosome2)
	choices = [visuallib.format_gamete_choice('', [draw_chromosome(candidate)])
		for candidate in candidates]
	answer_text = choices[candidates.index(answer)]
	question = bptools.formatBB_MC_Question(
		number, get_question_text(chromosome1, chromosome2), choices, answer_text)
	return question


def main() -> None:
	args = lettertranslib.parse_arguments()
	outfile = bptools.make_outfile()
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
