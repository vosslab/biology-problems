"""Cover the public chain generator and its JSON output boundary."""

# Standard Library
import sys
import json
import pathlib

# PIP3 modules
import pytest

# local repo modules
import bptools
from bpq_chains import writer


#============================================
@pytest.mark.parametrize(("flags", "expected_count"), [
	([], 1),
	(["--duplicate-runs", "3"], 3),
	(["--duplicates", "3", "--max-questions", "2"], 2),
	(["-d", "2", "-x", "3"], 2),
])
def test_write_complete_chains_in_order(
		monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path, flags: list[str], expected_count: int,
) -> None:
	"""Count complete draws and preserve HTML, part order, and ordered answer positions."""
	monkeypatch.chdir(tmp_path)
	monkeypatch.setattr(sys, "argv", ["some/path/example_chain.py", *flags])
	make_count = 0
	choices = ["<i>first</i>", "second", "third"]

	def make_chain() -> writer.QuestionChain:
		nonlocal make_count
		make_count += 1
		mc = bptools.formatBB_MC_Question(1, "<p>Which one?</p>", choices, "third")
		ma = bptools.formatBB_MA_Question(2, "<p>Which two?</p>", choices, ["third", "second"])
		matching = writer.MatchingPart("Match each", ("Prompt 1", "Prompt 2"), choices, (1, 1))
		return writer.QuestionChain(f"<p>Draw {make_count}: \u03b1</p>", [mc, ma, matching])

	outfile = tmp_path / "bpq-example_chain-chains.json"
	outfile.write_text("previous output", encoding="utf-8")
	writer.collect_and_write_chains(make_chain)
	assert make_count == expected_count
	assert set(tmp_path.iterdir()) == {outfile}
	output_text = outfile.read_text(encoding="utf-8")
	assert "\u03b1" in output_text
	result = json.loads(output_text)
	assert result["schema_version"] == 1
	assert all(chain["choice_font"] == "Atkinson Hyperlegible Next" for chain in result["chains"])
	assert [chain["setup_html"] for chain in result["chains"]] == [
		f"<p>Draw {number}: \u03b1</p>" for number in range(1, expected_count + 1)
	]
	for chain in result["chains"]:
		assert chain["parts"] == [
			{"kind": "MC", "stem_html": "<p>Which one?</p>", "choices_html": choices, "answer_indices": [2]},
			{"kind": "MA", "stem_html": "<p>Which two?</p>", "choices_html": choices, "answer_indices": [2, 1]},
			{
				"kind": "MATCH", "stem_html": "Match each", "choices_html": choices,
				"answer_indices": [1, 1], "prompts_html": ["Prompt 1", "Prompt 2"],
			},
		]


#============================================
@pytest.mark.parametrize(("answer_indices", "message"), [
	([0, 2], "invalid answer index 2"),
	([0, True], "invalid answer index True"),
	([0], "one answer index per prompt"),
])
def test_invalid_later_chain_preserves_previous_output(
		monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path, answer_indices: list[int], message: str,
) -> None:
	"""Reject the whole run when a later match is invalid."""
	monkeypatch.chdir(tmp_path)
	monkeypatch.setattr(sys, "argv", ["example.py", "-d", "2"])
	outfile = tmp_path / "bpq-example-chains.json"
	outfile.write_bytes(b"previous output\n")
	choices = ["first", "second"]
	prompts = ["Prompt 1", "Prompt 2"]
	mc = bptools.formatBB_MC_Question(1, "Which one?", choices, "first")
	draws = iter([
		writer.QuestionChain("Valid draw", [mc, mc]),
		writer.QuestionChain("Invalid draw", [mc, writer.MatchingPart("Match each", prompts, choices, answer_indices)]),
	])

	def make_chain() -> writer.QuestionChain:
		return next(draws)

	with pytest.raises(ValueError, match=f"Chain 2, part 2: .*{message}"):
		writer.collect_and_write_chains(make_chain)
	assert outfile.read_bytes() == b"previous output\n"
	assert set(tmp_path.iterdir()) == {outfile}


#============================================
@pytest.mark.parametrize("flag", ["-d", "-x"])
def test_nonpositive_count_is_a_cli_error(
		monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path, flag: str, capsys: pytest.CaptureFixture[str],
) -> None:
	"""Fail before drawing a scenario when a CLI count is zero."""
	monkeypatch.chdir(tmp_path)
	monkeypatch.setattr(sys, "argv", ["example.py", flag, "0"])

	def make_chain() -> writer.QuestionChain:
		pytest.fail("A bad CLI count must not call the generator")

	with pytest.raises(SystemExit) as error:
		writer.collect_and_write_chains(make_chain)
	assert error.value.code == 2
	assert "expected a positive integer" in capsys.readouterr().err
	assert not list(tmp_path.iterdir())


#============================================
def test_generator_options_share_chain_count_flags(monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path) -> None:
	"""Use generator options and the shared count cap in the same invocation."""
	monkeypatch.chdir(tmp_path)
	monkeypatch.setattr(sys, "argv", ["example.py", "-g", "6", "-d", "2", "-x", "1"])
	parser = writer.make_chain_parser()
	parser.add_argument("-g", "--num-genes", type=int, default=4)
	args = parser.parse_args()
	part = bptools.formatBB_MC_Question(1, "Which one?", ["first", "second"], "first")

	def make_chain() -> writer.QuestionChain:
		return writer.QuestionChain(
			f"Cross with {args.num_genes} genes", [part, part], choice_font="IBM Plex Sans Condensed")

	writer.collect_and_write_chains(make_chain, args=args)
	result = json.loads((tmp_path / "bpq-example-chains.json").read_text(encoding="utf-8"))
	assert [chain["setup_html"] for chain in result["chains"]] == ["Cross with 6 genes"]
	assert result["chains"][0]["choice_font"] == "IBM Plex Sans Condensed"


#============================================
def test_short_exam_option_is_opt_in() -> None:
	with pytest.raises(SystemExit) as error:
		writer.make_chain_parser().parse_args(["--short-exam"])
	assert error.value.code == 2
	parser = writer.make_chain_parser(short_exam_help="Generate a short exam.")
	assert not parser.parse_args([]).short_exam
	assert parser.parse_args(["-e"]).short_exam
	assert parser.parse_args(["--short-exam"]).short_exam
