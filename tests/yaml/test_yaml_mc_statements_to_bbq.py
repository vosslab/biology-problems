
import random

import pytest

from lib_test_utils import import_from_repo_path


def test_yaml_multiple_choice_statements_autoAddConflictRules_generates_and_prunes():
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")

	yaml_data = {
		"true_statements": {
			"truth1a": "T1a",
			"truth1b": "T1b",
			"truth2": "T2",
		},
		"false_statements": {
			"false1a": "F1a",
			"false1b": "F1b",
		},
	}

	mod.autoAddConflictRules(yaml_data)
	conflict_rules = yaml_data["conflict_rules"]

	assert "bool1" in conflict_rules
	assert conflict_rules["bool1"]["truth1a"] is True
	assert conflict_rules["bool1"]["truth1b"] is True
	assert conflict_rules["bool1"]["false1a"] is True
	assert conflict_rules["bool1"]["false1b"] is True

	# truth2 has no false2*, so that base should be pruned (len == 1)
	assert "bool2" not in conflict_rules


def test_yaml_multiple_choice_statements_checkIfConflict_uses_rules():
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")

	conflict_rules = {
		"bool1": {"truth1a": True, "false1b": True},
	}
	assert mod.checkIfConflict("truth1a", "false1b", conflict_rules) is True
	assert mod.checkIfConflict("truth2", "false1b", conflict_rules) is False


def test_yaml_multiple_choice_statements_filterOpposingStatements_groups_conflicts():
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")

	conflict_rules = {
		"bool1": {"truth1a": True, "false1": True, "false1a": True},
		"bool3": {"false3": True, "false3a": True},
	}
	opposing_tree = {
		"false1": "F1",
		"false1a": "F1a",
		"false3": "F3",
		"false3a": "F3a",
		"false9": "F9",
	}
	nested = mod.filterOpposingStatements("truth1a", opposing_tree, conflict_rules)

	flat = [s for group in nested for s in group]
	assert "F1" not in flat
	assert "F1a" not in flat
	assert "F3" in flat
	assert "F3a" in flat
	assert "F9" in flat

	lengths = sorted(len(group) for group in nested)
	assert lengths == [1, 2]


def test_yaml_multiple_choice_statements_writeQuestion_overrides_and_default():
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")

	yaml_data = {
		"topic": "biology",
		"connection_words": ["about"],
		"override_question_true": "<p>TRUE OVERRIDE</p>",
		"override_question_false": "<p>FALSE OVERRIDE</p>",
	}
	assert 'color: #127663' in mod.writeQuestion(yaml_data, True)
	assert 'color: #ba372a' in mod.writeQuestion(yaml_data, False)

	yaml_data2 = {
		"topic": "biology",
		"connection_words": ["about"],
	}
	q = mod.writeQuestion(yaml_data2, "maybe")
	assert "<strong>MAYBE</strong>" in q
	assert "biology" in q


def test_yaml_multiple_choice_statements_makeQuestionsFromStatement_calls_formatter(monkeypatch):
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")

	def fake_format(N, question_text, choices_list, answer_text):
		return f"MC\t{N}\t{answer_text}\t{len(choices_list)}\t{question_text}\n"

	monkeypatch.setattr(mod.bptools, "formatBB_MC_Question", fake_format)
	random.seed(0)

	main_statement = "alpha"
	opposing_nested = [["d1"], ["d2"], ["d3"], ["d4"]]
	question_text = "<p>Which is TRUE?</p>"
	replacement_rules = {"alpha": "ALPHA"}

	questions = mod.makeQuestionsFromStatement(main_statement, opposing_nested, question_text, replacement_rules)
	assert len(questions) >= 1
	for q in questions:
		assert q.startswith("MC\t")
		assert "<strong>ALPHA</strong>" in q
		assert "\t5\t" in q


def test_yaml_multiple_choice_statements_makeQuestionsFromStatement_honors_choice_count(monkeypatch):
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")

	def fake_format(N, question_text, choices_list, answer_text):
		return f"MC\t{N}\t{answer_text}\t{len(choices_list)}\t{question_text}\n"

	monkeypatch.setattr(mod.bptools, "formatBB_MC_Question", fake_format)
	main_statement = "correct"
	question_text = "Which is TRUE?"
	replacement_rules = None

	questions = mod.makeQuestionsFromStatement(
		main_statement, [["d1"], ["d2"], ["d3"], ["d4"], ["d5"]],
		question_text, replacement_rules, num_choices=4)
	assert questions
	assert all("\t4\t" in question for question in questions)

	questions = mod.makeQuestionsFromStatement(
		main_statement, [["d1"], ["d2"], ["d3"], ["d4"], ["d5"]],
		question_text, replacement_rules, num_choices=6)
	assert questions
	assert all("\t6\t" in question for question in questions)

	questions = mod.makeQuestionsFromStatement(
		main_statement, [["d1"], ["d2"], ["d3"]],
		question_text, replacement_rules, num_choices=5)
	assert questions == []


def test_yaml_multiple_choice_statements_num_choices_cli_validation(monkeypatch, tmp_path):
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")
	yaml_file = tmp_path / "statements.yml"
	yaml_file.touch()
	monkeypatch.setattr("sys.argv", ["generator", "-y", str(yaml_file), "--num-choices", "4"])
	assert mod.parse_arguments().num_choices == 4

	monkeypatch.setattr("sys.argv", ["generator", "-y", str(yaml_file), "-c", "3"])

	with pytest.raises(SystemExit) as error:
		mod.parse_arguments()
	assert error.value.code == 2


def test_statement_questions_format_each_field_once(monkeypatch: pytest.MonkeyPatch) -> None:
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")
	monkeypatch.setattr(mod, "random", random.Random(0))
	yaml_data = {
		"topic": "alleles",
		"connection_words": ["about"],
		"true_statements": {"truth1": "alleles differ"},
		"false_statements": {
			"false1": "alleles vanish",
			"false2": "alleles fly",
			"false3": "alleles sing",
			"false4": "alleles sleep",
			"false5": "alleles dance",
		},
		"conflict_rules": {},
		"replacement_rules": {"allele": "allele", "alleles": "alleles"},
	}
	questions = mod.sortStatements(yaml_data, nofalse=True, num_choices=4)
	assert len(questions) > 1
	for item in questions:
		assert item.question_text.count("<strong>alleles</strong>") == 1
		assert item.answer_text == "<strong>alleles</strong> differ"
		assert all(choice.startswith("<strong>alleles</strong> ") for choice in item.choices_list)
		item._validate()


@pytest.mark.parametrize("truth, color", [(True, "#127663"), (False, "#ba372a")])
def test_truth_labels_are_colored_in_default_and_custom_stems(truth, color):
	mod = import_from_repo_path("problems/multiple_choice_statements/yaml_mc_statements_to_bbq.py")
	word = "TRUE" if truth else "FALSE"
	for stem in (f"<p>Which is {word}?</p>", f"<p>Which is <strong>{word}</strong>?</p>"):
		data = {"topic": "biology", "override_question_true": stem,
			"override_question_false": stem}
		question = mod.writeQuestion(data, truth)
		assert f'color: {color}; font-weight: bold;' in question
		assert f'>{word}</span>' in question
		assert '?' in question
	question = mod.writeQuestion({"topic": "biology"}, truth)
	assert f'color: {color}; font-weight: bold;' in question
	assert mod.writeQuestion({"override_question_true": None}, True) is None
	assert mod.format_truth_words('<p title="TRUE">TRUE?</p>').startswith('<p title="TRUE">')
