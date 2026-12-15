"""Shared homework CLI and export adapter; all three question formats share one pipeline."""

# Standard Library
import json
import time
import random
import pathlib
import argparse
import functools
import dataclasses
import collections.abc

# local repo modules
import bptools
import pedigree_lib.questions as questions
import pedigree_lib.svg_output as svg_output
import pedigree_lib.html_output as html_output
import pedigree_lib.inheritance as inheritance
import pedigree_lib.similarity as similarity
import pedigree_lib.ranking as ranking
import pedigree_lib.scenarios as scenarios
import pedigree_lib.cache as cache

ASSUMPTIONS = '<p>Assume a rare trait, complete penetrance, and no new mutations.</p>'
AFFECTED_COLORS = {
	'black': '#111', 'darkred': '#970000', 'darkorange': '#802f00',
	'orange': '#674100', 'darkyellow': '#4b4c00', 'lime': '#295300',
	'darkgreen': '#005600', 'teal': '#005343', 'cyan': '#005253',
	'skyblue': '#054c79', 'darkblue': '#0032cc', 'navy': '#004890',
	'purple': '#76129b', 'magenta': '#8f005f', 'pink': '#920049',
}


#============================================
def parse_arguments(*, matching: bool = False) -> argparse.Namespace:
	"""Parse the shared pedigree command options.

	Returns:
		Parsed bptools and pedigree options; argparse exits on invalid combinations.
	"""
	parser = bptools.make_arg_parser(description='Generate pedigree inheritance homework. '
		'Difficulty combines family size, branching, and tracing depth; '
		'all levels use the same inheritance-evidence checks.')
	parser.set_defaults(num_choices=None)
	if matching:
		bptools.add_choice_args(parser, default=None)
	patterns = parser.add_mutually_exclusive_group()
	patterns.add_argument('-A', '--autosomal', action='store_true',
		help='Use only autosomal dominant and autosomal recessive patterns (two choices).')
	patterns.add_argument('--sex-linked', action='store_true',
		help='Use only X-linked dominant, X-linked recessive, and Y-linked patterns.')
	parser.add_argument('-s', '--seed', dest='seed', type=int, default=None,
		help=argparse.SUPPRESS)
	parser.add_argument('-r', '--review-dir', dest='review_dir', type=pathlib.Path, default=None,
		help=argparse.SUPPRESS)
	bank = parser.add_mutually_exclusive_group()
	bank.add_argument('--use-cache', dest='cache_mode', action='store_const', const='cache',
		help='Use eligible local pedigrees and generate any shortage (default when cache exists).')
	bank.add_argument('--fresh', dest='cache_mode', action='store_const', const='fresh',
		help='Generate new pedigrees and add them to the local bank.')
	parser.set_defaults(cache_mode='auto')
	colors = parser.add_mutually_exclusive_group()
	colors.add_argument('--affected-color', choices=AFFECTED_COLORS, default='black',
		help='Fill affected individuals with this dark color (default: black).')
	colors.add_argument('-C', '--random-color', dest='random_color', action='store_true',
		help='Choose one random dark fill color per question, shared by all its pedigrees.')
	difficulty = parser.add_mutually_exclusive_group()
	for level in ('easy', 'medium', 'rigorous'):
		difficulty.add_argument(f'-{level[0].upper()}', f'--{level}',
			dest='difficulty', action='store_const', const=level,
			help=f'Use {level} structural workload (default: easy).')
	difficulty.add_argument('-b', '--bonus', dest='difficulty', action='store_const', const='bonus',
		help='Use a 60-100-person family spanning 6-7 generations; only supported by write_pedigree_to_pattern.py.')
	parser.set_defaults(difficulty='easy')
	args = parser.parse_args()
	if args.num_choices is not None:
		max_choices = len(_allowed_modes(args))
		if not 2 <= args.num_choices <= max_choices:
			parser.error(f'--num-choices must be at least 2 and at most {max_choices} '
				'for the selected inheritance patterns')
	return args


#============================================
def _allowed_modes(args: argparse.Namespace) -> tuple[str, ...]:
	"""Return the inheritance patterns eligible for the selected scope."""
	if args.autosomal:
		return inheritance.AUTOSOMAL_MODES
	if args.sex_linked:
		return tuple(mode for mode in inheritance.MODES if mode not in inheritance.AUTOSOMAL_MODES)
	return inheritance.MODES


#============================================
def write_question(N: int, args: argparse.Namespace, rng: random.Random,
		scenario_iter: collections.abc.Iterator[tuple], question_format: str,
		modes: tuple[str, ...] = inheritance.MODES) -> object:
	"""Format an accepted MC or matching item for bptools.

	Args:
		N: Question number assigned by the shared collector.
		args: Parsed CLI options, including optional instructor review output.
		rng: Shared generator for case selection and presentation.
		scenario_iter: Prepared scenarios; each call consumes one, including collector retries.
		question_format: identify, select, or match.
		modes: Inheritance patterns offered in this run.

	Returns:
		Formatted bptools question item, or None when the finite pool is exhausted.
	"""
	scenario = next(scenario_iter, None)
	if scenario is None:
		return None
	cases = list(scenario)
	rng.shuffle(cases)
	affected_color = AFFECTED_COLORS[args.affected_color]
	if args.random_color:
		affected_color = rng.choice([color for name, color in AFFECTED_COLORS.items() if name != 'black'])
	drawings = [html_output.render_html(case.diagram, case.case.observations, affected_color)
		for case in cases]
	if args.review_dir is not None:
		_save_review(N, args.review_dir, cases, affected_color)
	if question_format == 'match':
		prompt = '<p>Match each pedigree to its most likely inheritance pattern. Use each pattern once.</p>'
		item = bptools.formatBB_MAT_Question(N, prompt + ASSUMPTIONS, drawings,
			[case.assessment.answer for case in cases])
	elif question_format == 'select':
		index = rng.randrange(len(cases))
		mode = cases[index].assessment.answer
		prompt = f'<p>Which pedigree most likely demonstrates <strong>{mode}</strong> inheritance?</p>'
		item = bptools.formatBB_MC_Question(N, prompt + ASSUMPTIONS, drawings, drawings[index])
	else:
		prompt = '<p>Which inheritance pattern is most likely demonstrated by this pedigree?</p>'
		choices = list(modes)
		rng.shuffle(choices)
		item = bptools.formatBB_MC_Question(N, drawings[0] + prompt + ASSUMPTIONS,
			choices, cases[0].assessment.answer)
	return item


#============================================
def _save_review(number: int, directory: pathlib.Path, cases: list, affected_color: str) -> None:
	directory.mkdir(parents=True, exist_ok=True)
	report = []
	for index, case in enumerate(cases, 1):
		name = f'question_{number:03d}_case_{index:02d}.svg'
		(directory / name).write_text(
			svg_output.render_svg(case.diagram, case.case.observations, affected_color),
			encoding='utf-8')
		assessment = case.assessment
		complexity = similarity.complexity(case.case.family)
		report.append(dict(svg=name, answer=assessment.answer,
			ranking_score=case.ranking_score, ranking_method=ranking.METHOD,
			ranking_features=ranking.measurements(case),
			complexity=dataclasses.asdict(complexity), complexity_sort_key=complexity.sort_key(),
			evidence=assessment.evidence[assessment.answer],
			compatible_modes=[mode for mode, result in assessment.compatibility.items() if result.compatible],
			attempts=case.attempts, rejections=case.rejections))
	(directory / f'question_{number:03d}_review.json').write_text(
		json.dumps(report, indent=2) + '\n', encoding='utf-8')
	if len(cases) > 1:
		comparisons = similarity.pairwise([case.case for case in cases])
		(directory / f'question_{number:03d}_similarity.json').write_text(
			json.dumps(comparisons, indent=2) + '\n', encoding='utf-8')


#============================================
def run(args: argparse.Namespace, question_format: str) -> None:
	"""Generate and export questions through the shared collector.

	Args:
		args: Parsed CLI options.
		question_format: identify, select, or match.

	Raises:
		questions.GenerationFailure: Procedural search or the scenario pool is exhausted.
	"""
	rng = random.Random(args.seed)
	# bptools/QTI own final choice obfuscation; seed their legacy RNG for byte reproducibility.
	random.seed(args.seed)
	modes = _allowed_modes(args)
	num_choices = args.num_choices if args.num_choices is not None else len(modes)
	requested = args.duplicates
	if args.max_questions is not None:
		requested = min(requested, args.max_questions)
	prepared = []
	if requested > 0:
		started = time.perf_counter()
		pedigrees_per_question = num_choices if question_format in ('select', 'match') else 1
		pool_size = 20 * args.duplicates * pedigrees_per_question
		print(f'Preparing {pool_size:,} valid pedigree candidates...')
		prepared = scenarios.build(rng, args.difficulty, question_format,
			pool_size=pool_size, minimum_scenarios=requested, cache_path=cache.path_for_level(args.difficulty),
			use_cache=args.cache_mode != 'fresh', modes=modes, num_choices=num_choices)
		elapsed = time.perf_counter() - started
		print(f'Prepared {len(prepared)} complete {question_format} scenarios in {elapsed:.2f} seconds.')
		if requested > len(prepared):
			raise questions.GenerationFailure(f'Requested {requested} questions, but the pool has '
				f'only {len(prepared)} complete {question_format} scenarios')
	# Select the best eligible scenarios, then randomize question order. Keep reserves for
	# collector duplicate rejection; retries consume new entries even when N stays unchanged.
	selected = prepared[:requested]
	rng.shuffle(selected)
	scenario_iter = iter(selected + prepared[requested:])
	writer = functools.partial(write_question, rng=rng, scenario_iter=scenario_iter,
		question_format=question_format, modes=modes)
	outfile_parts = [args.difficulty]
	if args.autosomal:
		outfile_parts.append('autosomal')
	elif args.sex_linked:
		outfile_parts.append('sex_linked')
	if num_choices < len(modes):
		outfile_parts.append(f'{num_choices}_choices')
	bptools.collect_and_write_questions(writer, args, bptools.make_outfile(*outfile_parts))
