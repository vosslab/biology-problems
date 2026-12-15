#!/usr/bin/env python3

"""
This program creates all permutations of matching pairs

MAT TAB question text TAB answer text TAB matching text TAB answer two text TAB matching two text
"""

import os
import re
import pprint
import random
import argparse

import bptools
from qti_package_maker.assessment_items import item_bank
from qti_package_maker.engines.bbq_text_upload import read_package as bbq_read_package

CONTENT_ID_RE = re.compile(r"<p>([0-9a-f]{4}_[0-9a-f]{4})</p>")

N = 0
QUESTIONS_PER_RUN = 2

#=======================
#=======================
#=======================
def permuteMatchingPairs(yaml_data, num_choices=None, max_questions=None):
	matching_pairs_dict = yaml_data['matching pairs']
	exclude_pairs_list = yaml_data.get('exclude pairs')
	if exclude_pairs_list is None:
		exclude_pairs_list = yaml_data.get('exclude_pairs') or []

	list_of_complete_questions = []
	keys_as_choices = yaml_data.get('keys as choices', False)

	#MAT TAB question text TAB answer text TAB matching text TAB answer two text TAB matching two text
	#"Match each of the following <keys> with their corresponding <values>"
	if yaml_data.get("question override") is None:
		prompt_side, choice_side = ('values', 'keys') if keys_as_choices else ('keys', 'values')
		question = ("<p>Match each of the following {0} with their corresponding {1}.</p>".format(
			yaml_data[f'{prompt_side} description'], yaml_data[f'{choice_side} description']))
	else:
		question = yaml_data.get("question override")
	unused_choices = yaml_data.get('unused choices') or []
	if len(unused_choices) == 0:
		question += '<p><i>Note:</i> Each choice will be used exactly once.</p>'
	elif len(unused_choices) == 1:
		question += '<p><i>Note:</i> One choice remains unused.</p>'
	else:
		question += '<p><i>Note:</i> Some choices remain unused.</p>'
	question = bptools.applyReplacementRulesToText(question, yaml_data.get('replacement_rules'))
	print("")
	#print("question", question)
	global N

	if num_choices is None:
		num_choices = yaml_data.get('items to match per question', 5)

	all_keys = list(matching_pairs_dict.keys())
	if num_choices > len(all_keys):
		print('No scenarios: num_choices ({0}) exceeds items ({1})'.format(num_choices, len(all_keys)))
		return list_of_complete_questions

	exclude_pair_set = {tuple(sorted((a, b))) for a, b in exclude_pairs_list}

	def _is_allowed(answers_list) -> bool:
		if len(exclude_pair_set) == 0:
			return True
		answer_set = set(answers_list)
		for a, b in exclude_pair_set:
			if a in answer_set and b in answer_set:
				return False
		return True

	attempts = 0
	max_attempts = max(50, QUESTIONS_PER_RUN * 40)
	while len(list_of_complete_questions) < QUESTIONS_PER_RUN and attempts < max_attempts:
		attempts += 1
		comb = tuple(sorted(random.sample(all_keys, num_choices)))
		answers_list = list(comb)
		if _is_allowed(answers_list) is False:
			continue
		random.shuffle(answers_list)
		matching_list = []
		for key in answers_list:
			if isinstance(key, list):
				key = random.choice(key)
			value = matching_pairs_dict[key]
			if isinstance(value, list):
				value = random.choice(value)
			matching_list.append(value)
		prompts, choices = (matching_list, answers_list) if keys_as_choices else (answers_list, matching_list)
		choices.extend(unused_choices)
		N += 1
		prompts = bptools.applyReplacementRulesToList(prompts, yaml_data.get('replacement_rules'))
		choices = bptools.applyReplacementRulesToList(choices, yaml_data.get('replacement_rules'))
		complete_question = bptools.formatBB_MAT_Question(N, question, prompts, choices)
		list_of_complete_questions.append(complete_question)

	print('Generated {0} scenarios this run (attempts: {1})'.format(len(list_of_complete_questions), attempts))

	# list_of_complete_questions = bptools.applyReplacementRulesToList(
	#     list_of_complete_questions, yaml_data.get('replacement_rules'),
	# )
	return list_of_complete_questions

#=======================
#=======================
def parse_arguments():
	parser = argparse.ArgumentParser(description='Process some integers.')
	parser.add_argument('-f', '-y', '--file', metavar='<file>', type=str, dest='input_yaml_file',
		required=True, help='YAML input file to process')
	parser.add_argument('-x', '--max-questions', metavar='#', type=int, dest='max_questions',
		help='max number of questions', default=199)
	parser.add_argument('-d', '--duplicate-runs', metavar='#', type=int, dest='duplicate_runs',
		help='if more than one value is provided for each choice, run duplicates', default=1)
	parser.add_argument('-c', '--num-choices', metavar='#', type=int, dest='num_choices',
		help='how many choices to have for each question', default=None)
	parser = bptools.add_anticheat_args(parser)
	parser = bptools.add_bbexport_args(parser)
	args = parser.parse_args()
	if not os.path.isfile(args.input_yaml_file):
		parser.error(f'YAML input file does not exist: {args.input_yaml_file}')
	return args

#=======================
#=======================
def main():
	args = parse_arguments()
	bptools.apply_anticheat_args(args)

	yaml_data = bptools.readYamlFile(args.input_yaml_file)
	pprint.pprint(yaml_data)

	list_of_complete_questions = []
	for i in range(args.duplicate_runs):
		list_of_complete_questions += permuteMatchingPairs(yaml_data, args.num_choices, args.max_questions)

	# dedup pass: remove duplicates BEFORE trimming to max_questions
	deduped_questions = []
	skipped_dupes = 0
	seen_content_ids = set()
	output_item_bank = item_bank.ItemBank(allow_mixed=False)
	for i, question_output in enumerate(list_of_complete_questions, start=1):
		bbformat_question = bptools.normalize_question_output(question_output, str(i))
		if bbformat_question is None:
			continue
		# check for duplicate content_id from the embedded CRC16
		match = CONTENT_ID_RE.search(bbformat_question)
		if match is not None:
			content_id = match.group(1)
			if content_id in seen_content_ids:
				skipped_dupes += 1
				continue
			seen_content_ids.add(content_id)
		# check for duplicate via ItemBank re-parse
		item_cls = bbq_read_package.make_item_cls_from_line(bbformat_question)
		if item_cls is None:
			continue
		before_count = len(output_item_bank.items_dict_key_list)
		output_item_bank.add_item_cls(item_cls)
		after_count = len(output_item_bank.items_dict_key_list)
		if after_count == before_count:
			skipped_dupes += 1
			continue
		deduped_questions.append(bbformat_question)

	if skipped_dupes > 0:
		print(f"Removed {skipped_dupes} duplicate questions.")
	print(f"{len(deduped_questions)} unique questions remain after dedup.")

	# trim after dedup so we keep as many unique questions as possible
	if len(deduped_questions) > args.max_questions:
		print(f"Too many questions ({len(deduped_questions)}), trimming to {args.max_questions}")
		random.shuffle(deduped_questions)
		deduped_questions = deduped_questions[:args.max_questions]

	# write deduped questions to file
	outfile = 'bbq-MATCH-' + os.path.splitext(os.path.basename(args.input_yaml_file))[0] + '-questions.txt'
	bptools.write_questions_to_file(
		deduped_questions, outfile, args.bbexport, args.html_to_image,
		selftest=args.selftest, open_selftest=args.open_selftest,
		image_scale=args.image_scale, image_scale_supplied=args.image_scale_supplied)

#=======================
#=======================
if __name__ == '__main__':
	main()
