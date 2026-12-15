#General Toosl for These Problems
import os
import re
import random
import zlib
import sys
import inspect
import copy
import argparse
import subprocess
import tempfile
import zipfile
import pathlib
import html
import webbrowser
from collections import defaultdict

import tabulate

from qti_package_maker import package_interface
from qti_package_maker.common import anti_cheat
from qti_package_maker.common import yaml_tools
from qti_package_maker.common import string_functions
from qti_package_maker.assessment_items import validator
from qti_package_maker.assessment_items import item_types
from qti_package_maker.engines.bbq_text_upload import write_item as bbq_write_item
from qti_package_maker.engines.human_readable import write_item as human_write_item

answer_histogram = defaultdict(int)
question_count = 0
letters = 'ABCDEFGHJKMNPQRSTUWXYZ'
crc16_dict = {}

allow_insert_hidden_terms = True
allow_no_click_div = True
default_insert_hidden_terms = False
default_no_click_div = False
SINGLE_QUESTION_ATTEMPT_MULTIPLIER = 4

nocheater = anti_cheat.AntiCheat()
nocheater.use_insert_hidden_terms = default_insert_hidden_terms
nocheater.use_no_click_div = default_no_click_div

#==========================
def _patch_anticheat_insert_hidden_terms():
	"""
	Compatibility shim for qti_package_maker AntiCheat API changes.

	Some versions call insert_hidden_terms(text, hidden_term_bank) while others define
	insert_hidden_terms(text) and store the term bank on self.
	"""
	sig = inspect.signature(anti_cheat.AntiCheat.insert_hidden_terms)
	if len(sig.parameters) == 2:
		original = anti_cheat.AntiCheat.insert_hidden_terms

		def insert_hidden_terms(self, text_content: str, hidden_term_bank=None) -> str:
			return original(self, text_content)

		anti_cheat.AntiCheat.insert_hidden_terms = insert_hidden_terms


_patch_anticheat_insert_hidden_terms()

#==========================
def _get_hidden_terms_default() -> bool:
	return bool(default_insert_hidden_terms and allow_insert_hidden_terms)

#==========================
def _get_no_click_default() -> bool:
	return bool(default_no_click_div and allow_no_click_div)

#==========================
def _apply_anticheat_args(args):
	hidden_terms = _get_hidden_terms_default()
	noclick_div = _get_no_click_default()
	if hasattr(args, 'hidden_terms') and args.hidden_terms is not None:
		hidden_terms = bool(args.hidden_terms)
	if hasattr(args, 'noclick_div') and args.noclick_div is not None:
		noclick_div = bool(args.noclick_div)
	if not allow_insert_hidden_terms:
		hidden_terms = False
	if not allow_no_click_div:
		noclick_div = False
	nocheater.use_insert_hidden_terms = bool(hidden_terms)
	nocheater.use_no_click_div = bool(noclick_div)

#==========================
def apply_anticheat_args(args):
	"""
	Apply CLI anti-cheat flags to the global AntiCheat settings.
	"""
	_apply_anticheat_args(args)

#==========================
def add_anticheat_args(parser):
	"""
	Add shared anti-cheat flags to an argparse parser.
	"""
	parser.add_argument(
		'--hidden-terms', dest='hidden_terms', action='store_true',
		help=argparse.SUPPRESS
	)
	parser.set_defaults(hidden_terms=_get_hidden_terms_default())

	parser.add_argument(
		'--noclick-div', dest='noclick_div', action='store_true',
		help=argparse.SUPPRESS
	)
	parser.set_defaults(noclick_div=_get_no_click_default())
	return parser

#==========================
def add_bbexport_args(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
	"""
	Add shared Blackboard export and self-test flags to an argparse parser.
	"""
	parser.add_argument(
		'-B', '--bbexport', dest='bbexport', action='store_true',
		help='Also create a Blackboard pool export ZIP.'
	)
	parser.set_defaults(bbexport=False)
	parser.add_argument(
		'-I', '--html-to-image', dest='html_to_image', action='store_true',
		help='Convert all HTML tables and RDKit canvases to packaged PNGs (requires -B).'
	)
	parser.set_defaults(html_to_image=False)
	parser.add_argument(
		'-Z', '--image-scale', dest='image_scale', action=_ImageScaleAction, type=_positive_image_scale,
		default=4,
		help='Render packaged PNGs at this pixel scale (default: 4; requires -I).'
	)
	parser.set_defaults(image_scale_supplied=False)
	parser.add_argument(
		'--selftest', action='store_true',
		help='Also save an HTML self-test of one randomly selected question.'
	)
	parser.add_argument(
		'-O', '--open-selftest', action='store_true',
		help='Save an HTML self-test and open it in the default browser.'
	)
	return parser

#==========================
def _positive_image_scale(value: str) -> int:
	"""Parse the positive raster scale used by HTML-to-image conversion."""
	try:
		scale = int(value)
	except ValueError as error:
		raise argparse.ArgumentTypeError('image scale must be a positive integer') from error
	if scale < 1:
		raise argparse.ArgumentTypeError('image scale must be a positive integer')
	return scale

#==========================
class _ImageScaleAction(argparse.Action):
	"""Record explicit scale selection so it cannot silently do nothing."""

	def __call__(self, parser, namespace, value, option_string=None) -> None:
		setattr(namespace, self.dest, value)
		setattr(namespace, 'image_scale_supplied', True)

#==========================
def _validate_image_scale(image_scale: int) -> None:
	"""Reject invalid scale values before a PNG render can allocate pixels."""
	# ASVS 2.2.1: accept only positive integer scale factors at this boundary.
	if not isinstance(image_scale, int) or isinstance(image_scale, bool) or image_scale < 1:
		raise ValueError('image scale must be a positive integer')

#==========================
def _get_git_root(path=None):
	"""Return the absolute path of the repository root."""
	if path is None:
		# Use the path of the script
		path = os.path.dirname(os.path.abspath(__file__))
	try:
		base = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=path, universal_newlines=True).strip()
		return base
	except subprocess.CalledProcessError:
		# Not inside a git repository
		return None

#==========================
def get_repo_path(*parts: str | os.PathLike[str]) -> str:
	"""Build an absolute path from the Git root of this checkout."""
	git_root = _get_git_root()
	if git_root is None:
		raise FileNotFoundError("Unable to locate git root for repository path resolution.")
	return os.path.join(git_root, *parts)

#==========================
def get_repo_data_path(*parts: str | os.PathLike[str]) -> str:
	"""Build an absolute path under the repository's data directory."""
	return get_repo_path("data", *parts)

#==========================
def choose_student_names(count: int) -> list[str]:
	"""Sample distinct names from the repository list, escaped for HTML text."""
	with open(get_repo_data_path('student_names.txt'), encoding='utf-8') as names_file:
		names = list(dict.fromkeys(line.strip() for line in names_file if line.strip()))
	# Encode file content for the HTML text context.
	selected = [html.escape(name).encode('ascii', 'xmlcharrefreplace').decode('ascii')
		for name in random.sample(names, count)]
	return selected

#===========================================================
#===========================================================
def number_to_ordinal(integer):
	return string_functions.number_to_ordinal(integer)
#==========================
def number_to_cardinal(integer):
	return string_functions.number_to_cardinal(integer)
#==========================
def makeQuestionPretty(question):
	return string_functions.make_question_pretty(question)
#==========================
def html_monospace(txt, use_nbsp=True):
	return string_functions.html_monospace(txt, use_nbsp)
#==========================
def colorHTMLText(text, hex_code):
	return string_functions.html_color_text(text, hex_code)
#==========================
def generate_gene_letters(num_genes, shift=-1, clear=False):
	return string_functions.generate_gene_letters(num_genes, shift, clear)
#==========================
def checkAscii(mystr):
	return string_functions.check_ascii(mystr)
#==========================
def getCrc16_FromString(mystr):
	return string_functions.get_crc16_from_string(mystr)

#===========================================================
#===========================================================
def readYamlFile(yaml_file):
	return yaml_tools.read_yaml_file(yaml_file)

#===========================================================
#===========================================================
def is_valid_html(html_str: str) -> bool:
	return validator.validate_html(html_str)


#===========================================================
#===========================================================
def min_difference(numbers: list) -> int:
	from qti_package_maker.common import color_wheel
	return color_wheel.min_difference(numbers)
#==========================
def __getattr__(name: str) -> object:
	"""Load the public palette attributes only when a caller requests them."""
	if name not in ('color_wheel', 'dark_color_wheel', 'light_color_wheel',
			'extra_light_color_wheel'):
		raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
	from qti_package_maker.common import color_wheel
	if name == 'color_wheel':
		return color_wheel
	return getattr(color_wheel, name)
#==========================
def get_indices_for_color_wheel(num_colors, color_wheel_length):
	from qti_package_maker.common import color_wheel
	return color_wheel.get_indices_for_color_wheel(num_colors, color_wheel_length)
#==========================
def default_color_wheel(num_colors, my_color_wheel=None):
	from qti_package_maker.common import color_wheel
	if my_color_wheel is None:
		my_color_wheel = color_wheel.dark_color_wheel
	return color_wheel.default_color_wheel(num_colors, my_color_wheel)
#==========================
def light_and_dark_color_wheel(num_colors, dark_color_wheel=None, light_color_wheel=None):
	from qti_package_maker.common import color_wheel
	return color_wheel.light_and_dark_color_wheel(num_colors, dark_color_wheel, light_color_wheel)
#==========================
def write_html_color_table(filename):
	from qti_package_maker.common import color_wheel
	color_wheel.write_html_color_table(filename)
#==========================
def _default_color_wheel_calc(num_colors=4):
	from qti_package_maker.common import color_wheel
	return color_wheel.default_color_wheel_calc(num_colors)
#==========================
def make_color_wheel(r, g, b, degree_step=40):
	from qti_package_maker.common import color_wheel
	return color_wheel.make_color_wheel(r, g, b, degree_step)

#===================================================================================
#===================================================================================
#===================================================================================

#==========================
def print_histogram():
	sys.stderr.write("=== Answer Choice Histogram ===\n")
	keys = list(answer_histogram.keys())
	keys.sort()
	total_answers = 0
	values_row = []
	for key in keys:
		count = answer_histogram[key]
		total_answers += count
		values_row.append(count)
	headers = list(keys)
	headers.append("TOTAL")
	values_row.append(total_answers)
	table_text = tabulate.tabulate(
		[values_row],
		headers=headers,
		tablefmt="fancy_grid"
	)
	print(table_text, file=sys.stderr)
	sys.stderr.write("Total Questions = {0:d}; Total Answers = {1:d}\n".format(question_count, total_answers))

#===================================================================================
#===================================================================================
#===================================================================================

#==========================
def _add_base_args(parser):
	"""
	Add base CLI arguments for common generators.

	Args:
		parser (argparse.ArgumentParser): Argument parser to extend.

	Returns:
		argparse.ArgumentParser: The updated parser.
	"""
	parser.add_argument(
		'-d', '--duplicate-runs', '--duplicates', metavar='#', type=int, dest='duplicates',
		help='Number of accepted questions to generate; rejected attempts are redrawn.',
		default=2
	)
	parser.add_argument(
		'-x', '--max-questions', type=int, dest='max_questions',
		default=None, help='Maximum number of questions to keep.'
	)
	parser = add_anticheat_args(parser)
	parser = add_bbexport_args(parser)
	return parser

#==========================
def _add_base_args_batch(parser):
	"""
	Add base CLI arguments for batch generators with a default cap.

	Args:
		parser (argparse.ArgumentParser): Argument parser to extend.

	Returns:
		argparse.ArgumentParser: The updated parser.
	"""
	parser = _add_base_args(
		parser
	)
	parser.set_defaults(max_questions=99)
	return parser

#==========================
def make_arg_parser(description=None, batch=False):
	"""
	Create a standard argument parser with base args.

	Args:
		description (str): Optional parser description.
		batch (bool): Use batch defaults when True.

	Returns:
		argparse.ArgumentParser: Configured parser.
	"""
	if description is None:
		description = "Generate blackboard questions."
	parser = argparse.ArgumentParser(description=description)
	if batch:
		parser = _add_base_args_batch(
			parser
		)
	else:
		parser = _add_base_args(
			parser
		)
	return parser

#==========================
def add_choice_args(parser, default=5):
	"""
	Add a standard number-of-choices argument.

	Args:
		parser (argparse.ArgumentParser): Argument parser to extend.
		default (int | None): Default number of choices.

	Returns:
		argparse.ArgumentParser: The updated parser.
	"""
	parser.add_argument(
		'-c', '--num-choices', metavar='#', type=int, dest='num_choices',
		help="Number of choices to create.", default=default
	)
	return parser

#==========================
def add_hint_args(parser, hint_default=True, dest='hint'):
	"""
	Add standard hint and no-hint boolean flags.

	Args:
		parser (argparse.ArgumentParser): Argument parser to extend.
		hint_default (bool): Default hint setting.
		dest (str): Destination name for the parsed value.

	Returns:
		argparse.ArgumentParser: The updated parser.
	"""
	parser.add_argument(
		'--hint', dest=dest, action='store_true',
		help='Include a hint in the question'
	)
	parser.add_argument(
		'--no-hint', dest=dest, action='store_false',
		help='Do not include a hint in the question'
	)
	parser.set_defaults(**{dest: hint_default})
	return parser

#==========================
def add_scenario_args(parser, dest='scenario_order', default='random'):
	"""
	Add a standard scenario-order toggle for scripts that precompute a scenario list.

	By default, we prefer random ordering for student assessment use-cases.
	"""
	group = parser.add_mutually_exclusive_group(required=False)
	group.add_argument(
		'--sorted', dest=dest, action='store_const', const='sorted',
		help='Use deterministic sorted scenario order.'
	)
	group.add_argument(
		'--random', dest=dest, action='store_const', const='random',
		help='Use randomized scenario order (default).'
	)
	parser.set_defaults(**{dest: default})
	return parser

#==========================
def add_question_format_args(parser, types_list=None, required=True, default=None):
	"""
	Add standard question format arguments.

	Args:
		parser (argparse.ArgumentParser): Argument parser to extend.
		types_list (list): Allowed question formats (ma, mc, num, fib).
		required (bool): Require one of the options.
		default (str | None): Default when not required.

	Returns:
		argparse.ArgumentParser: The updated parser.
	"""
	if types_list is None:
		types_list = ['mc', 'num']
	allowed_types = ['ma', 'mc', 'num', 'fib']
	clean_types = []
	for format_name in types_list:
		format_text = str(format_name).lower()
		if format_text not in allowed_types:
			sys.stderr.write(
				"WARNING: unknown question format ignored ({0})\n".format(format_text)
			)
			continue
		if format_text in clean_types:
			continue
		clean_types.append(format_text)
	if len(clean_types) == 0:
		raise ValueError("No valid question formats were provided.")
	dest = 'question_type'
	question_group = parser.add_mutually_exclusive_group(required=required)
	question_group.add_argument(
		'--format', dest=dest, type=str,
		choices=tuple(clean_types),
		help='Set the question format.'
	)
	if 'mc' in clean_types:
		question_group.add_argument(
			'--mc', '--multiple-choice', dest=dest, action='store_const', const='mc',
			help='Set question format to multiple choice'
		)
	if 'ma' in clean_types:
		question_group.add_argument(
			'--ma', '--multiple-answer', dest=dest, action='store_const', const='ma',
			help='Set question format to multiple answer'
		)
	if 'num' in clean_types:
		question_group.add_argument(
			'--num', '--numeric', dest=dest, action='store_const', const='num',
			help='Set question format to numeric'
		)
	if 'fib' in clean_types:
		question_group.add_argument(
			'--fib', '--fill-in-blank', dest=dest, action='store_const', const='fib',
			help='Set question format to fill in the blank'
		)
	if required is False and default is not None:
		parser.set_defaults(**{dest: default})
	return parser

#==========================
def add_difficulty_args(parser, dest='difficulty', default='medium', *, include_bonus=False):
	"""
	Add standard difficulty arguments with an optional Bonus level.

	Args:
		parser (argparse.ArgumentParser): Argument parser to extend.
		dest (str): Destination name for the parsed value.
		default (str): Default difficulty.
		include_bonus (bool): Enable -b / --bonus for generators that support it.

	Returns:
		argparse.ArgumentParser: The updated parser.
	"""
	difficulties = ('easy', 'medium', 'rigorous')
	if include_bonus:
		difficulties += ('bonus',)
	difficulty_group = parser.add_mutually_exclusive_group(required=False)
	difficulty_group.add_argument(
		'--difficulty', dest=dest, type=str,
		choices=difficulties,
		help='Set difficulty level'
	)
	difficulty_group.add_argument(
		'-E', '--easy', dest=dest, action='store_const', const='easy',
		help='Set difficulty to easy'
	)
	difficulty_group.add_argument(
		'-M', '--medium', dest=dest, action='store_const', const='medium',
		help='Set difficulty to medium'
	)
	difficulty_group.add_argument(
		'-R', '--rigorous', dest=dest, action='store_const', const='rigorous',
		help='Set difficulty to rigorous'
	)
	if include_bonus:
		difficulty_group.add_argument(
			'-b', '--bonus', dest=dest, action='store_const', const='bonus',
			help='Set difficulty to bonus'
		)
	parser.set_defaults(**{dest: default})
	return parser

#==========================
def _warn_shortfall(question_count: int, requested_questions: int, attempts: int) -> None:
	"""
	Warn when collection does not reach its requested accepted-question count.

	Args:
		question_count (int): Number of accepted questions.
		requested_questions (int): Requested number of accepted questions.
		attempts (int): Number of generation attempts made.
	"""
	if question_count >= requested_questions:
		return
	sys.stderr.write(
		"WARNING: generated {0} of {1} questions after {2} attempts\n".format(
			question_count, requested_questions, attempts
		)
	)


#==========================
def _get_single_question_limits(args: argparse.Namespace) -> tuple[int, int]:
	"""Return the accepted-question target and bounded redraw budget for one-item writers."""
	target_questions = args.duplicates
	if args.max_questions is not None:
		target_questions = min(target_questions, args.max_questions)
	max_attempts = target_questions * SINGLE_QUESTION_ATTEMPT_MULTIPLIER
	return target_questions, max_attempts

#==========================
def _prepare_question_text(question_text: str, question_label: str):
	"""
	Validate and normalize a question string.

	Args:
		question_text (str): Question string or None.
		question_label (str): Label for warnings (usually question number).

	Returns:
		str | None: Normalized question string or None to skip.
	"""
	if question_text is None:
		return None
	if not isinstance(question_text, str):
		sys.stderr.write(
			"WARNING: non-string question skipped ({0})\n".format(question_label)
		)
		return None
	if len(question_text.strip()) == 0:
		sys.stderr.write(
			"WARNING: empty question skipped ({0})\n".format(question_label)
		)
		return None
	check_text = question_text
	if check_text.endswith("\n"):
		check_text = check_text[:-1]
	if "\n" in check_text or "\r" in check_text:
		sys.stderr.write(
			"WARNING: internal newline skipped ({0})\n".format(question_label)
		)
		return None
	if question_text.endswith("\n") is False:
		question_text += "\n"
	return question_text

#==========================
def _is_item_cls_like(value) -> bool:
	"""
	Check whether a value looks like a qti_package_maker item class.
	"""
	if value is None:
		return False
	if isinstance(value, str):
		return False
	if hasattr(value, "_validate") is False:
		return False
	if hasattr(value, "item_type") is False:
		return False
	return True

#==========================
def _get_item_kind(item_cls) -> str:
	"""
	Resolve canonical item kind name used by bbq writer functions.
	"""
	item_type = getattr(item_cls, "item_type", None)
	if isinstance(item_type, str) and len(item_type) > 0:
		item_type = item_type.upper()
		if item_type == "MAT":
			return "MATCH"
		return item_type
	class_name = item_cls.__class__.__name__.upper()
	if class_name == "MAT":
		return "MATCH"
	return class_name

#==========================
def _serialize_item_cls_to_bbq_text(item_cls):
	"""
	Convert an item class into a single-line BBQ text question.
	"""
	item_kind = _get_item_kind(item_cls)
	item_copy = copy.deepcopy(item_cls)

	use_no_click_before = nocheater.use_no_click_div
	if item_kind in ("FIB", "MULTI_FIB", "NUM", "ORDER"):
		nocheater.use_no_click_div = False

	try:
		nocheat_item_cls = nocheater.modify_item_cls(item_copy)
	finally:
		nocheater.use_no_click_div = use_no_click_before

	if item_kind == "MC":
		nocheat_item_cls.answer_text = nocheat_item_cls.choices_list[nocheat_item_cls.answer_index]
	elif item_kind == "MA":
		nocheat_item_cls.answers_list = [nocheat_item_cls.choices_list[idx] for idx in nocheat_item_cls.answer_index_list]
	elif item_kind == "FIB":
		nocheat_item_cls.answers_list = item_copy.answers_list

	nocheat_item_cls._validate()

	writer_map = {
		"MC": bbq_write_item.MC,
		"MA": bbq_write_item.MA,
		"MATCH": bbq_write_item.MATCH,
		"FIB": bbq_write_item.FIB,
		"MULTI_FIB": bbq_write_item.MULTI_FIB,
		"NUM": bbq_write_item.NUM,
		"ORDER": bbq_write_item.ORDER,
	}
	writer_fn = writer_map.get(item_kind)
	if writer_fn is None:
		raise TypeError(f"unsupported item type for BBQ serialization: {item_kind}")
	return writer_fn(nocheat_item_cls)

#==========================
def normalize_question_output(question_value, question_label: str = "?"):
	"""
	Normalize a generated question output into a BBQ line string.

	Args:
		question_value: Either a legacy BBQ string or an item_cls object.
		question_label (str): Label for warnings.

	Returns:
		str | None: Prepared BBQ line text or None when invalid.
	"""
	if _is_item_cls_like(question_value):
		try:
			question_text = _serialize_item_cls_to_bbq_text(question_value)
		except Exception as exc:
			sys.stderr.write(
				"WARNING: item serialization failed ({0}): {1}\n".format(question_label, exc)
			)
			return None
		return _prepare_question_text(question_text, question_label)
	return _prepare_question_text(question_value, question_label)

#==========================
def _should_print_histogram(questions_list: list) -> bool:
	"""
	Check whether questions include MC/MA prefixes.

	Args:
		questions_list (list): List of question strings.

	Returns:
		bool: True when MC/MA questions are present.
	"""
	for question_text in questions_list:
		if _is_item_cls_like(question_text):
			return len(answer_histogram) > 0
		if question_text.startswith("MC\t") or question_text.startswith("MA\t"):
			return True
	return False

#==========================
def _get_question_identity(question_value):
	"""
	Build a stable identity key for duplicate filtering.
	"""
	if _is_item_cls_like(question_value):
		item_crc16 = getattr(question_value, "item_crc16", None)
		if isinstance(item_crc16, str) and len(item_crc16) > 0:
			return ("item_crc16", item_crc16)
		return ("item_repr", repr(question_value))
	if isinstance(question_value, str):
		prepared = _prepare_question_text(question_value, "?")
		if prepared is None:
			return None
		return ("string", prepared.rstrip("\n"))
	return None

#==========================
def _sync_histogram_from_item_cls_questions(questions: list):
	"""
	Rebuild MC/MA histogram counters from accepted item_cls questions only.
	"""
	bptools_has_only_item_cls = True
	for question_value in questions:
		if _is_item_cls_like(question_value) is False:
			bptools_has_only_item_cls = False
			break
	if bptools_has_only_item_cls is False:
		return
	answer_histogram.clear()
	global question_count
	question_count = 0
	for item_cls in questions:
		item_type = getattr(item_cls, "item_type", "").upper()
		if item_type == "MC":
			answer_histogram[letters[item_cls.answer_index]] += 1
		elif item_type == "MA":
			for answer_index in item_cls.answer_index_list:
				answer_histogram[letters[answer_index]] += 1
		question_count += 1

#==========================
def _collect_questions(write_question, args, print_histogram_flag=True) -> list:
	"""
	Collect questions from a single-question writer.

	Args:
		write_question (callable): Function that returns a question string or None.
		args (argparse.Namespace): Parsed arguments with duplicates and max_questions.
		print_histogram_flag (bool): Print histogram when MC/MA questions are present.

	Returns:
		list: List of question strings.
	"""
	_apply_anticheat_args(args)
	questions = []
	seen_question_ids = set()
	skipped_duplicates = 0
	n = 0
	target_questions, max_attempts = _get_single_question_limits(args)
	attempts = 0
	for _ in range(max_attempts):
		attempts += 1
		question_text = write_question(n + 1, args)
		if isinstance(question_text, list):
			sys.stderr.write(
				"WARNING: write_question returned a list; use collect_question_batches\n"
			)
			continue
		if _is_item_cls_like(question_text):
			prepared_question = question_text
		else:
			prepared_question = _prepare_question_text(question_text, str(n + 1))
		if prepared_question is None:
			continue
		question_identity = _get_question_identity(prepared_question)
		if question_identity is not None and question_identity in seen_question_ids:
			skipped_duplicates += 1
			continue
		if question_identity is not None:
			seen_question_ids.add(question_identity)
		questions.append(prepared_question)
		n += 1
		if n >= target_questions:
			break
	if skipped_duplicates > 0:
		sys.stderr.write(
			"INFO: skipped {0} duplicate questions during collection\n".format(skipped_duplicates)
		)
	_sync_histogram_from_item_cls_questions(questions)
	if print_histogram_flag and _should_print_histogram(questions):
		print_histogram()
	_warn_shortfall(n, target_questions, attempts)
	return questions

#==========================
def collect_question_batches(write_question_batch, args, print_histogram_flag=True) -> list:
	"""
	Collect questions from a batch writer.

	Args:
		write_question_batch (callable): Function that returns a list of questions.
		args (argparse.Namespace): Parsed arguments with duplicates and max_questions.
		print_histogram_flag (bool): Print histogram when MC/MA questions are present.

	Returns:
		list: List of question strings.
	"""
	_apply_anticheat_args(args)
	global _warned_collect_question_batches
	try:
		warned = _warned_collect_question_batches
	except NameError:
		warned = False
	if warned is False:
		_warned_collect_question_batches = True
		sys.stderr.write(
			"DEPRECATION WARNING: bptools.collect_question_batches is a legacy pattern; "
			"prefer single-question writers with bptools.collect_and_write_questions, "
			"and use a prebuilt SCENARIOS list with shuffle-once + modulo-N selection. "
			"Only use batch writers when one attempt must emit multiple questions.\n"
		)
	questions = []
	seen_question_ids = set()
	skipped_duplicates = 0
	n = 0
	max_questions = args.max_questions
	for _ in range(args.duplicates):
		batch = write_question_batch(n + 1, args)
		if batch is None:
			sys.stderr.write(
				"WARNING: write_question_batch returned None; expected list\n"
			)
			continue
		if not isinstance(batch, list):
			sys.stderr.write(
				"WARNING: write_question_batch did not return a list; skipped\n"
			)
			continue
		if len(batch) == 0:
			continue
		for question_text in batch:
			if _is_item_cls_like(question_text):
				prepared_question = question_text
			else:
				prepared_question = _prepare_question_text(question_text, str(n + 1))
			if prepared_question is None:
				continue
			question_identity = _get_question_identity(prepared_question)
			if question_identity is not None and question_identity in seen_question_ids:
				skipped_duplicates += 1
				continue
			if question_identity is not None:
				seen_question_ids.add(question_identity)
			questions.append(prepared_question)
			n += 1
			if max_questions is not None and n >= max_questions:
				break
		if max_questions is not None and n >= max_questions:
			break
	if skipped_duplicates > 0:
		sys.stderr.write(
			"INFO: skipped {0} duplicate questions during collection\n".format(skipped_duplicates)
		)
	_sync_histogram_from_item_cls_questions(questions)
	if print_histogram_flag and _should_print_histogram(questions):
		print_histogram()
	if max_questions is not None:
		_warn_shortfall(n, max_questions, args.duplicates)
	return questions

#==========================
def make_outfile(*parts) -> str:
	"""
	Build a bbq output filename with optional suffix parts.

	Args:
		parts (tuple): Optional suffix parts to append to the filename.

	Returns:
		str: Output filename.
	"""
	# Backward compatibility:
	# - historical call sites used `make_outfile(None, ...)` or `make_outfile(__file__, ...)`
	#   even though the base name is already derived from sys.argv[0].
	# - some older call sites used `make_outfile("MC")` intending "MC" as a suffix part.
	if len(parts) > 0 and parts[0] is None:
		parts = parts[1:]
	elif len(parts) > 0:
		first = str(parts[0]).strip()
		looks_like_path = (
			(os.sep in first)
			or ("/" in first)
			or ("\\" in first)
			or first.endswith(".py")
		)
		if looks_like_path:
			parts = parts[1:]

	main_file = getattr(sys.modules.get("__main__"), "__file__", None)
	if isinstance(main_file, str) and main_file.endswith(".py") and main_file not in ("<stdin>", "<string>"):
		script_path = main_file
	else:
		script_path = sys.argv[0]
		if isinstance(script_path, str):
			if script_path in ("-c", "-m") or (not script_path.endswith(".py")):
				# Wrapper fallback: when argv[0] is not a useful script path, check for a
				# nearby *.py argument.
				for idx in (1, 2):
					if len(sys.argv) <= idx:
						break
					cand = sys.argv[idx]
					if isinstance(cand, str) and cand.endswith(".py") and cand not in ("<stdin>", "<string>"):
						script_path = cand
						break

	if script_path is None or len(str(script_path)) == 0:
		script_name = "script"
	else:
		script_name = os.path.splitext(os.path.basename(script_path))[0]
	suffix = ""
	for part in parts:
		if part is None:
			continue
		part_text = str(part)
		if len(part_text) == 0:
			continue
		suffix += f"-{part_text}"
	outfile = f"bbq-{script_name}{suffix}-questions.txt"
	return outfile

#==========================
def _get_blackboard_export_path(outfile: str | os.PathLike) -> tuple[str, str, str]:
	"""
	Validate a BBQ filename and derive its adjacent Blackboard export ZIP path.

	ASVS 2.1.1, 2.2.1, and 5.3.2: the filename follows the documented
	``bbq-<name>-questions.txt`` structure before its trusted basename controls
	another path.
	"""
	outfile_path = os.fspath(outfile)
	filename = os.path.basename(outfile_path)
	match = re.fullmatch(r"bbq-(.+)-questions\.txt", filename)
	if match is None:
		raise ValueError(
			f"BBQ filename '{filename}' does not match "
			"'bbq-<name>-questions.txt'."
		)
	core_name = match.group(1)
	output_dir = os.path.dirname(outfile_path)
	export_name = f"bez-{core_name}.zip"
	if output_dir:
		export_path = os.path.join(output_dir, export_name)
	else:
		export_path = export_name
	return outfile_path, export_path, core_name

#==========================
def _validate_blackboard_export_zip(export_path: str) -> None:
	"""Validate the minimum Blackboard pool files in an export ZIP."""
	if zipfile.is_zipfile(export_path) is False:
		raise RuntimeError(f"Blackboard export is not a valid ZIP: {export_path}")
	with zipfile.ZipFile(export_path, "r") as export_zip:
		bad_member = export_zip.testzip()
		if bad_member is not None:
			raise RuntimeError(
				f"Blackboard export contains an unreadable file ({bad_member}): "
				f"{export_path}"
			)
		archive_names = set(export_zip.namelist())
	required_names = {"imsmanifest.xml", "res00002.dat"}
	missing_names = sorted(required_names - archive_names)
	if missing_names:
		missing_text = ", ".join(missing_names)
		raise RuntimeError(
			f"Blackboard export is missing required files ({missing_text}): {export_path}"
		)

#==========================
def export_bbq_to_blackboard(
		outfile: str | os.PathLike,
		html_to_image: bool = False,
		*, image_scale: int = 4) -> str:
	"""
	Convert a BBQ text file into an adjacent Blackboard pool export ZIP.

	The BBQ file remains available if conversion fails. The ZIP is built at a
	temporary adjacent path and replaces the destination only after validation.
	When requested, all HTML tables and RDKit canvases become packaged PNGs.
	"""
	_validate_image_scale(image_scale)
	outfile_path, export_path, package_name = _get_blackboard_export_path(outfile)
	if os.path.isfile(outfile_path) is False:
		raise FileNotFoundError(f"BBQ input file not found: {outfile_path}")

	qti_packer = package_interface.QTIPackageInterface(
		package_name=package_name,
		verbose=False,
		allow_mixed=True,
	)
	qti_packer.read_package(outfile_path, "bbq_text_upload")
	if len(qti_packer.item_bank) == 0:
		raise ValueError(f"No assessment items were found in BBQ file: {outfile_path}")

	export_engine = qti_packer.init_engine("blackboard_export_zip")
	unsupported_types = sorted({
		item_cls.item_type
		for item_cls in qti_packer.item_bank
		if not callable(getattr(export_engine.write_item, item_cls.item_type, None))
	})
	if unsupported_types:
		unsupported_text = ", ".join(unsupported_types)
		raise ValueError(
			"Blackboard export ZIP does not support question types: "
			f"{unsupported_text}"
		)

	temporary_dir = os.path.dirname(export_path) or "."
	temporary_fd, temporary_path = tempfile.mkstemp(
		prefix=".bez-",
		suffix=".tmp",
		dir=temporary_dir,
	)
	os.close(temporary_fd)
	# ASVS 16.5.3: publish only after conversion and validation both succeed.
	try:
		engine_options = (
			{"html_to_image": True, "image_scale": image_scale}
			if html_to_image else None
		)
		saved_path = qti_packer.save_package(
			"blackboard_export_zip",
			temporary_path,
			engine_options=engine_options,
		)
		if saved_path is None:
			raise RuntimeError("Blackboard export did not create a ZIP file.")
		if os.path.abspath(os.fspath(saved_path)) != os.path.abspath(temporary_path):
			raise RuntimeError(
				f"Blackboard export wrote an unexpected path: {saved_path}"
			)
		_validate_blackboard_export_zip(temporary_path)
		os.replace(temporary_path, export_path)
	finally:
		if os.path.exists(temporary_path):
			os.unlink(temporary_path)

	print(f"... saved Blackboard export ZIP to {export_path}\n")
	return export_path

#==========================
def export_bbq_to_selftest(outfile: str | os.PathLike, open_browser: bool = False) -> str:
	"""Save one random question with the QTI self-test engine and optionally open it."""
	outfile_path, _, package_name = _get_blackboard_export_path(outfile)
	export_path = os.path.join(os.path.dirname(outfile_path), f"selftest-{package_name}.html")
	qti_packer = package_interface.QTIPackageInterface(
		package_name=package_name, verbose=False, allow_mixed=True,
	)
	qti_packer.read_package(outfile_path, "bbq_text_upload")
	if len(qti_packer.item_bank) == 0:
		raise ValueError(f"No assessment items were found in BBQ file: {outfile_path}")
	qti_packer.save_package("html_selftest", export_path)
	# The engine emits an embeddable fragment; supply a standalone browser document.
	preview_path = pathlib.Path(export_path)
	fragment = preview_path.read_text()
	# ASVS 1.2.1: escape the filename-derived title in its HTML text context.
	title = html.escape(package_name)
	document = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
	document += '<meta name="viewport" content="width=device-width, initial-scale=1">'
	document += f'<title>{title}</title>'
	document += '<style>:root { color-scheme: light; } '
	document += 'body { background: #fff; color: #111; font-family: sans-serif; '
	document += 'line-height: 1.5; margin: 24px; }</style></head>'
	document += f'<body data-md-color-scheme="default">\n{fragment}\n</body></html>\n'
	preview_path.write_text(document, encoding="utf-8")
	# ASVS 1.2.2: encode the local path as a file URI, including spaces and URL delimiters.
	preview_url = pathlib.Path(export_path).resolve().as_uri()
	print(f"... saved HTML self-test to {export_path}\n{preview_url}\n")
	if open_browser and not webbrowser.open(preview_url, new=2):
		print(f"Could not open a browser automatically. Open this URL: {preview_url}")
	return export_path

#==========================
def _check_image_export(
		bbexport: bool, html_to_image: bool, image_scale_supplied: bool = False) -> None:
	"""Validate image-export options before generation or writing."""
	if image_scale_supplied and not html_to_image:
		raise ValueError('--image-scale requires -I or --html-to-image.')
	if not html_to_image:
		return
	if not bbexport:
		raise ValueError("HTML-to-image export requires -B or --bbexport.")

#==========================
def _write_questions_to_file(
		questions: list,
		outfile: str | os.PathLike,
		bbexport: bool = False,
		html_to_image: bool = False,
		selftest: bool = False,
		open_selftest: bool = False,
		*, image_scale: int = 4, image_scale_supplied: bool = False) -> None:
	"""
	Write questions to a file and print status messages.

	Args:
		questions (list): List of question strings.
		outfile (str): Output filename.
		bbexport (bool): Also create a Blackboard pool export ZIP.
		html_to_image (bool): Convert all HTML tables and RDKit canvases to packaged PNGs.
		image_scale (int): Pixel scale for packaged PNGs when html_to_image is enabled.
		selftest (bool): Also save one random question as an HTML self-test.
		open_selftest (bool): Save the self-test and open it in the default browser.
	"""
	if html_to_image and not bbexport:
		raise ValueError("HTML-to-image export requires -B or --bbexport.")
	question_count = len(questions)
	word = "question" if question_count == 1 else "questions"
	print(f"\nWriting {question_count} {word} to file: {outfile}")
	with open(outfile, "w") as f:
		for i, question_text in enumerate(questions, start=1):
			prepared_question = normalize_question_output(question_text, str(i))
			if prepared_question is None:
				continue
			f.write(prepared_question)
	print(f"... saved {question_count} {word} to {outfile}\n")
	if selftest or open_selftest:
		export_bbq_to_selftest(outfile, open_browser=open_selftest)
	if not bbexport:
		return
	if not html_to_image:
		export_bbq_to_blackboard(outfile)
		return
	# ASVS 16.5.3: propagate export errors after saving the question file.
	export_bbq_to_blackboard(outfile, html_to_image=True, image_scale=image_scale)

#==========================
def write_questions_to_file(
		questions: list,
		outfile: str | os.PathLike,
		bbexport: bool = False,
		html_to_image: bool = False,
		selftest: bool = False,
		open_selftest: bool = False,
		*, image_scale: int = 4, image_scale_supplied: bool = False) -> None:
	"""
	Public wrapper for writing questions to a file.

	Prefer `collect_and_write_questions(...)` in scripts.
	"""
	if html_to_image:
		_validate_image_scale(image_scale)
	_check_image_export(bbexport, html_to_image, image_scale_supplied)
	return _write_questions_to_file(
		questions, outfile, bbexport, html_to_image, selftest, open_selftest,
		image_scale=image_scale, image_scale_supplied=image_scale_supplied)

#==========================
def collect_and_write_questions(write_question, args, outfile, print_histogram_flag=True) -> list:
	"""
	Collect questions and write them to a file.

	Args:
		write_question (callable): Function that returns a question string or None.
		args (argparse.Namespace): Parsed arguments with duplicates and max_questions.
		outfile (str): Output filename.
		print_histogram_flag (bool): Print histogram when MC/MA questions are present.

	Returns:
		list: List of question strings.
	"""
	html_to_image = getattr(args, 'html_to_image', False)
	image_scale = getattr(args, 'image_scale', 4)
	image_scale_supplied = getattr(args, 'image_scale_supplied', False)
	if html_to_image:
		_validate_image_scale(image_scale)
	_check_image_export(args.bbexport, html_to_image, image_scale_supplied)
	questions = _collect_questions(write_question, args, print_histogram_flag)
	_write_questions_to_file(
		questions,
		outfile,
		args.bbexport,
		html_to_image,
		getattr(args, 'selftest', False),
		getattr(args, 'open_selftest', False),
		image_scale=image_scale, image_scale_supplied=image_scale_supplied,
	)
	return questions

#===================================================================================
#===================================================================================
#===================================================================================

def formatBB_MC_Question(N: int, question_text: str, choices_list, answer_text):
	# deal with item classes
	item_cls = item_types.MC(question_text, choices_list, answer_text)
	item_cls.item_number = N
	item_cls._validate()
	# update histogram
	for i, choice_text in enumerate(choices_list):
		if choice_text == answer_text:
			answer_histogram[letters[i]] += 1
	# get format
	human_readable_text = human_write_item.MC(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")

	# update countr and return
	global question_count
	question_count += 1
	return item_cls

#=====================
def formatBB_MA_Question(N: int, question_text: str, choices_list, answers_list,
		min_answers_required: int = 2, allow_all_correct: bool = False):
	# deal with item classes
	item_cls = item_types.MA(question_text, choices_list, answers_list, min_answers_required, allow_all_correct)
	item_cls.item_number = N
	item_cls._validate()
	# update histogram
	for i, choice_text in enumerate(choices_list):
		if choice_text in answers_list:
			answer_histogram[letters[i]] += 1
	# get format
	human_readable_text = human_write_item.MA(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")

	# update counter and return
	global question_count
	question_count += 1
	return item_cls

#=====================
def _has_existing_color_markup(text: str | None) -> bool:
	if text is None:
		return False
	return re.search(r'color\s*[:=]', str(text), flags=re.IGNORECASE) is not None

def _color_matching_labels(labels: list) -> list[str]:
	labels = [str(label) for label in labels]
	if any(_has_existing_color_markup(p) for p in labels):
		return labels

	unique_sorted = sorted(set(labels), key=lambda s: s.casefold())
	if len(unique_sorted) == 0:
		return labels

	from qti_package_maker.common import color_wheel
	palette = list(color_wheel.dark_color_wheel.values())

	# Use qti_package_maker's color-wheel selection logic, but make it deterministic
	# by seeding from the label set (so the same label set gets the same colors).
	seed_material = "\n".join(unique_sorted).encode("utf-8", errors="replace")
	seed = zlib.crc32(seed_material) & 0xFFFFFFFF
	random_state = random.getstate()
	random.seed(seed)
	try:
		indices = color_wheel.get_indices_for_color_wheel(len(unique_sorted), len(palette))
	finally:
		random.setstate(random_state)

	colors = [palette[i] for i in indices]
	color_map = {label: colors[i] for i, label in enumerate(unique_sorted)}
	return [colorHTMLText(label, color_map[label]) for label in labels]

def formatBB_MAT_Question(N: int, question_text: str, prompts_list, choices_list):
	return _format_matching_item(N, question_text, _color_matching_labels(prompts_list), choices_list)


def formatBB_YMATCH_Question(N: int, question_text: str, prompts_list: list,
		choices_list: list) -> item_types.MATCH:
	"""Keep authored styling on numbered prompts and color the lettered choices."""
	return _format_matching_item(N, question_text, prompts_list, _color_matching_labels(choices_list))


def _format_matching_item(N: int, question_text: str, prompts_list: list,
		choices_list: list) -> item_types.MATCH:
	item_cls = item_types.MATCH(question_text, prompts_list, choices_list)
	item_cls.item_number = N
	item_cls._validate()
	# get format
	human_readable_text = human_write_item.MATCH(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")
	# update counter and return
	global question_count
	question_count += 1
	return item_cls

#=====================
def formatBB_FIB_Question(N: int, question_text: str, answers_list):
	# deal with item classes
	item_cls = item_types.FIB(question_text, answers_list)
	item_cls.item_number = N
	item_cls._validate()
	# get format
	human_readable_text = human_write_item.FIB(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")

	# update counter and return
	global question_count
	question_count += 1
	return item_cls

#=====================
def formatBB_FIB_PLUS_Question(N: int, question_text: str, answer_map: dict) -> str:
	# deal with item classes
	item_cls = item_types.MULTI_FIB(question_text, answer_map)
	item_cls.item_number = N
	item_cls._validate()
	# get format
	human_readable_text = human_write_item.MULTI_FIB(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")

	# update counter and return
	global question_count
	question_count += 1
	return item_cls

#=====================
def formatBB_NUM_Question(N: int, question_text: str, answer_float, tolerance_float, tol_message=True):
	# deal with item classes
	item_cls = item_types.NUM(question_text, answer_float, tolerance_float, tol_message)
	item_cls.item_number = N
	item_cls._validate()
	# get format
	human_readable_text = human_write_item.NUM(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")

	# update counter and return
	global question_count
	question_count += 1
	return item_cls

#=====================
def formatBB_ORD_Question(N: int, question_text: str, ordered_answers_list):
	# deal with item classes
	item_cls = item_types.ORDER(question_text, ordered_answers_list)
	item_cls.item_number = N
	item_cls._validate()
	# get format
	human_readable_text = human_write_item.ORDER(item_cls)
	if human_readable_text is not None:
		print(f"{N:3d}. {human_readable_text}")

	# update counter and return
	global question_count
	question_count += 1
	return item_cls

#===================================================================================
#===================================================================================
#===================================================================================

#=======================
#=======================

base_replacement_rule_dict = {
	' not ': ' <strong>NOT</strong> ', #BOLD BLACK
	' Not ': ' <strong>NOT</strong> ', #BOLD BLACK
	' NOT ': ' <strong>NOT</strong> ', #BOLD BLACK
	' false ': ' <span style="color: #ba372a;"><strong>FALSE</strong></span> ', #BOLD RED
	' False ': ' <span style="color: #ba372a;"><strong>FALSE</strong></span> ', #BOLD RED
	' FALSE ': ' <span style="color: #ba372a;"><strong>FALSE</strong></span> ', #BOLD RED
	' true ': ' <span style="color: #127663;"><strong>TRUE</strong></span> ', #BOLD GREEN
	' True ': ' <span style="color: #127663;"><strong>TRUE</strong></span> ', #BOLD GREEN
	' TRUE ': ' <span style="color: #127663;"><strong>TRUE</strong></span> ', #BOLD GREEN
	'  ': ' ',
}

#=======================
def append_clear_font_space_to_text(string_text):
	return f'<span style="letter-spacing: 1px;">{string_text}</span>'

#=======================
def append_clear_font_space_to_list(list_of_text_strings):
	new_list_of_text_strings = []
	for string_text in list_of_text_strings:
		new_string_text = append_clear_font_space_to_text(string_text)
		new_list_of_text_strings.append(new_string_text)
	return new_list_of_text_strings

#=======================
def _compile_replacement_rules(replacement_rule_dict):
	"""Prepare literal replacements once for a text string or a list of items."""
	if replacement_rule_dict is None:
		print("no replacement rules found")
		replacement_rule_dict = base_replacement_rule_dict
	else:
		replacement_rule_dict |= base_replacement_rule_dict

	formatted_replacements = {}
	for find_text, replace_text in replacement_rule_dict.items():
		if not replace_text.startswith('<strong>'):
			replace_text = f'<strong>{replace_text}</strong>'
		formatted_replacements[find_text] = replace_text

	# Prefer "phenotypes" over "phenotype" when both start at the same position.
	ordered_keys = sorted(formatted_replacements, key=len, reverse=True)
	literal_patterns = []
	for key in ordered_keys:
		literal_patterns.append(re.escape(key))
	pattern = re.compile("|".join(literal_patterns))
	return pattern, formatted_replacements

#=======================
def _replace_text_once(text_string, pattern, formatted_replacements):
	"""Replace matches in the original text without rescanning inserted markup."""
	if not isinstance(text_string, str):
		raise TypeError(f"value is not string: {text_string}")

	def replacement_for_match(match):
		original_text = match.group(0)
		return formatted_replacements[original_text]

	# A callback also preserves literal backslashes in replacement values.
	replaced_text = pattern.sub(replacement_for_match, text_string)
	return replaced_text

#=======================
def applyReplacementRulesToText(text_string, replacement_rule_dict):
	"""Apply literal rules once; the longest key wins at each original position."""
	pattern, replacements = _compile_replacement_rules(replacement_rule_dict)
	replaced_text = _replace_text_once(text_string, pattern, replacements)
	return replaced_text

#=======================
def applyReplacementRulesToList(list_of_text_strings, replacement_rule_dict):
	"""Apply one replacement pass to strings or the text fields of item objects."""
	pattern, replacements = _compile_replacement_rules(replacement_rule_dict)
	new_list_of_text_strings = []
	for text_string in list_of_text_strings:
		if _is_item_cls_like(text_string):
			for attr_name in (
				"question_text",
				"answer_text",
				"choices_list",
				"answers_list",
				"prompts_list",
				"matching_list",
			):
				if hasattr(text_string, attr_name):
					attr_value = getattr(text_string, attr_name)
					if isinstance(attr_value, str):
						new_value = _replace_text_once(attr_value, pattern, replacements)
						setattr(text_string, attr_name, new_value)
					elif isinstance(attr_value, list):
						new_values = []
						for value in attr_value:
							if isinstance(value, str):
								value = _replace_text_once(value, pattern, replacements)
							new_values.append(value)
						setattr(text_string, attr_name, new_values)
			new_list_of_text_strings.append(text_string)
			continue
		new_value = _replace_text_once(text_string, pattern, replacements)
		new_list_of_text_strings.append(new_value)
	return new_list_of_text_strings
