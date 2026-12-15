"""Write ordered groups of assessment parts with a shared setup."""

# Standard Library
import sys
import json
import argparse
import pathlib
import tempfile
import dataclasses
import collections.abc

# PIP3 modules
from qti_package_maker.assessment_items import item_types


@dataclasses.dataclass(frozen=True)
class MatchingPart:
	"""Match each prompt to a position in one reusable choice bank."""

	stem_html: str
	prompts_html: list[str] | tuple[str, ...]
	choices_html: list[str] | tuple[str, ...]
	answer_indices: list[int] | tuple[int, ...]


@dataclasses.dataclass(frozen=True)
class QuestionChain:
	"""One setup and its parts in assessment order."""

	setup_html: str
	parts: collections.abc.Sequence[item_types.MC | item_types.MA | MatchingPart]
	choice_font: str = "Atkinson Hyperlegible Next"


#============================================
def _positive_int(value: str) -> int:
	count = int(value)
	if count < 1:
		raise argparse.ArgumentTypeError("expected a positive integer")
	return count


#============================================
def make_chain_parser(description: str = "Generate complete BPQ question chains.", *,
		short_exam_help: str | None = None) -> argparse.ArgumentParser:
	"""Build the shared chain CLI and enable short exam mode when its help is supplied."""
	parser = argparse.ArgumentParser(description=description)
	parser.add_argument(
		"-d", "--duplicates", "--duplicate-runs", dest="duplicates", type=_positive_int,
		default=1, help="Number of chains to generate (default: 1).",
	)
	parser.add_argument(
		"-x", "--max-questions", dest="max_questions", type=_positive_int,
		help="Cap the number of complete chains.",
	)
	if short_exam_help is not None:
		parser.add_argument("-e", "--short-exam", action="store_true", help=short_exam_help)
	return parser


#============================================
def _require_html(value: object, name: str, location: str) -> None:
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"{location}: {name} must be a nonblank HTML string")


#============================================
def _require_html_list(values: object, name: str, minimum: int, location: str) -> None:
	if not isinstance(values, (list, tuple)) or len(values) < minimum:
		raise ValueError(f"{location}: {name} must contain at least {minimum} HTML strings")
	for position, value in enumerate(values, start=1):
		_require_html(value, f"{name} entry {position}", location)


#============================================
def _encode_part(part: item_types.MC | item_types.MA | MatchingPart, location: str) -> dict:
	if isinstance(part, MatchingPart):
		kind = "MATCH"
		stem = part.stem_html
		choices = part.choices_html
		indices = part.answer_indices
	elif isinstance(part, item_types.MC):
		kind = "MC"
		stem = part.question_text
		choices = part.choices_list
		indices = [part.answer_index]
	elif isinstance(part, item_types.MA):
		kind = "MA"
		stem = part.question_text
		choices = part.choices_list
		indices = part.answer_index_list
	else:
		raise ValueError(f"{location}: expected an MC, MA, or MatchingPart object")

	_require_html(stem, "stem_html", location)
	_require_html_list(choices, "choices_html", 2, location)
	if not isinstance(indices, (list, tuple)) or not indices:
		raise ValueError(f"{location}: answer_indices must be a nonempty list of choice positions")
	for index in indices:
		if type(index) is not int or not 0 <= index < len(choices):
			raise ValueError(f"{location}: invalid answer index {index!r} for {len(choices)} choices")
	if kind == "MA" and len(set(indices)) != len(indices):
		raise ValueError(f"{location}: MA answer indices must be distinct")

	encoded = {
		"kind": kind, "stem_html": stem, "choices_html": list(choices), "answer_indices": list(indices),
	}
	if isinstance(part, MatchingPart):
		_require_html_list(part.prompts_html, "prompts_html", 2, location)
		if len(part.prompts_html) != len(indices):
			raise ValueError(f"{location}: MATCH requires one answer index per prompt")
		encoded["prompts_html"] = list(part.prompts_html)
	return encoded


#============================================
def _encode_chain(chain: QuestionChain, number: int) -> dict:
	location = f"Chain {number}"
	if not isinstance(chain, QuestionChain):
		raise ValueError(f"{location}: expected a QuestionChain object")
	_require_html(chain.setup_html, "setup_html", location)
	if not isinstance(chain.choice_font, str) or not chain.choice_font.strip():
		raise ValueError(f"{location}: choice_font must be a nonblank font family")
	if not isinstance(chain.parts, collections.abc.Sequence) or len(chain.parts) < 2:
		raise ValueError(f"{location}: parts must contain at least two questions")
	parts = [
		_encode_part(part, f"{location}, part {position}")
		for position, part in enumerate(chain.parts, start=1)
	]
	encoded = {"setup_html": chain.setup_html, "choice_font": chain.choice_font.strip(), "parts": parts}
	return encoded


#============================================
def collect_and_write_chains(
		make_chain: collections.abc.Callable[[], QuestionChain], *, args: argparse.Namespace | None = None,
) -> None:
	"""Generate complete chains and atomically replace the generator's JSON result."""
	if args is None:
		args = make_chain_parser().parse_args()
	count = args.duplicates
	if args.max_questions is not None:
		count = min(count, args.max_questions)
	chains = [_encode_chain(make_chain(), number) for number in range(1, count + 1)]
	result = {"schema_version": 1, "chains": chains}
	outfile = pathlib.Path(f"bpq-{pathlib.Path(sys.argv[0]).stem}-chains.json")
	with tempfile.TemporaryDirectory(dir=outfile.parent) as temp_dir:
		temp_path = pathlib.Path(temp_dir, outfile.name)
		with temp_path.open("w", encoding="utf-8") as handle:
			json.dump(result, handle, ensure_ascii=False, indent=2)
			handle.write("\n")
		temp_path.replace(outfile)
