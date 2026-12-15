"""Protect the notation and answer distinctions taught by the cytogenetics generators."""

import re

import pytest
import yaml
from lxml import html

from lib_test_utils import import_from_repo_path


FOLDER = "problems/inheritance-problems/cytogenetic_notation"
cyto_notation_lib = import_from_repo_path(f"{FOLDER}/cyto_notation_lib.py")


def visible_text(markup: str) -> str:
	return html.fragment_fromstring(markup, create_parent=True).text_content()


def test_autosomal_change_follows_sex_chromosomes() -> None:
	assert cyto_notation_lib.karyotype_text(47, "XX", "+21") == "47,XX,+21"
	assert cyto_notation_lib.karyotype_text(45, "XY", "-21") == "45,XY,-21"


@pytest.mark.parametrize("first_division, gametes, failed_structure", [
	(True, [5, 5, 7, 7], "homologous chromosomes"),
	(False, [5, 6, 6, 7], "sister chromatids"),
])
def test_nondisjunction_key_follows_gamete_counts(
		first_division: bool, gametes: list[int], failed_structure: str) -> None:
	nondisjunction = import_from_repo_path(f"{FOLDER}/cyto_nondisjunction_from_gamete_counts.py")
	stem, _, answer = nondisjunction.question_data(6, first_division)
	assert list(map(int, re.findall(r"\d+", visible_text(stem)))) == [12, *gametes]
	assert failed_structure in answer.lower()
	assert answer.endswith("meiosis I" if first_division else "meiosis II")


def test_count_distractor_is_separate_from_reversing_gain_and_loss() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cyto_disorder_karyotypes.py")
	target = "48,XXY,+21"
	choices = disorders.distractor_pool(target, disorders.describe(target), []).values()
	assert "47,XXY,+21" in choices
	assert "46,XXY,-21" in choices
	assert "45,XXY,-21" not in choices

	rob = "46,XX,rob(14;21)(q10;q10),+21"
	choices = disorders.distractor_pool(rob, disorders.describe(rob), []).values()
	assert "47,XX,rob(14;21)(q10;q10),+21" in choices
	assert "45,XX,rob(14;21)(q10;q10)" in choices


def test_reading_a_subband_and_ordering_same_band_choices() -> None:
	subband = import_from_repo_path(f"{FOLDER}/cyto_band_label_parts.py")
	band_order = import_from_repo_path(f"{FOLDER}/cyto_band_proximity.py")
	stem, choices, answer = subband.question_data("4q21.23", 5)
	label = html.fragment_fromstring(stem, create_parent=True).find(".//strong")
	assert label.text_content() == "4q21.23"
	assert [part.text_content() for part in label] == ["4", "q"]
	assert visible_text(answer) == "Region 2, band 1, sub-band 2, subdivision 3"
	assert "Region 21, band 2, sub-band 3" in map(visible_text, choices)
	assert "Region 2, band 1, sub-band 23" in map(visible_text, choices)
	assert choices.count(answer) == 1

	bands = [(1, 1, "2"), (1, 1, "1"), (1, 1, "3")]
	_, proximal = band_order.band_choices("22", "q", bands, "proximal")
	_, distal = band_order.band_choices("22", "q", bands, "distal")
	assert visible_text(proximal) == "22q11.1"
	assert visible_text(distal) == "22q11.3"
	assert f'color: {cyto_notation_lib.REFERENCE_COLOR};">22q<' in proximal
	assert f'color: {cyto_notation_lib.SUBBAND_COLOR};">.3<' in distal


def test_disorder_choices_exclude_equivalent_mosaic_and_keep_distinct_complement() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cyto_disorder_karyotypes.py")
	target = "45,X[8]/46,XY[12]"
	reversed_target = "mos 46,XY[12]/45,X[8]"
	other_complement = "45,X[8]/46,XX[12]"
	description = disorders.describe(target)
	assert "one X chromosome (8 of 20 cells)" in description
	assert "one X chromosome and one Y chromosome (12 of 20 cells)" in description
	assert disorders.describe(reversed_target) == description
	assert disorders.describe(other_complement) != description
	pool = disorders.distractor_pool(target, description, [reversed_target, other_complement])
	assert description not in pool
	assert disorders.describe(other_complement) in pool
	assert "mos 45,X[12]/46,XY[8]" in pool.values()
	assert "two X chromosomes and one Y chromosome" in disorders.describe("47,XXY")
	assert "one X chromosome and two Y chromosomes" in disorders.describe("47,XYY")
	styled = disorders.describe(reversed_target, styled=True)
	assert visible_text(styled) == description
	assert html.fragment_fromstring(styled, create_parent=True).xpath('.//span/text()') == [
		'8 of 20 cells', '12 of 20 cells']
	assert visible_text(cyto_notation_lib.karyotype_html(reversed_target)) == reversed_target


def test_translocation_retains_the_chromosome_breakpoint_pairings() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cyto_disorder_karyotypes.py")
	description = disorders.describe("46,XX,t(9;22)(q34;q11.2)")
	assert "between 9q34 and 22q11.2" in description
	assert disorders.describe("46,XX,t(22;9)(q11.2;q34)") == description
	assert disorders.describe("46,XX,t(9;22)(q11.2;q34)") != description
	assert "between Xp21 and 1q32" in disorders.describe("46,X,t(X;1)(p21;q32)")


def test_colored_karyotype_description_keeps_chromosome_counts_with_units() -> None:
	cells = cyto_notation_lib.parse_karyotype("46,XX,del(5)(p15.2)")
	description = cyto_notation_lib.describe_karyotype(cells, styled=True)
	spans = html.fragment_fromstring(description, create_parent=True).xpath('.//span/text()')
	assert spans == ["46 chromosomes", "two X chromosomes", "deletion"]
	assert visible_text(description) == cyto_notation_lib.describe_karyotype(cells)


def test_parse_inversion_with_a_sex_chromosome_breakpoint() -> None:
	cells = cyto_notation_lib.parse_karyotype("46,Y,inv(X)(p21q24)")
	assert "an inversion from Xp21 to Xq24" in cyto_notation_lib.describe_karyotype(cells)


def test_bundled_karyotypes_follow_mosaic_order_and_count_rules() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cyto_disorder_karyotypes.py")
	with open(disorders.DATA_FILE, encoding="utf-8") as handle:
		entries = yaml.safe_load(handle)["chromosomal disorders"]
	for entry in entries.values():
		for notation in entry["notation"]:
			cells = cyto_notation_lib.parse_karyotype(notation)
			assert cyto_notation_lib.format_karyotype(cells) == notation
			if len(cells) > 1:
				assert cells[-1][:3] in ((46, "XX", ()), (46, "XY", ()))
				assert all(cell[3] > 0 for cell in cells)
			for count, complement, events, _ in cells:
				gains = sum(event.startswith("+") for event in events)
				losses = sum(event.startswith(("-", "rob(")) for event in events)
				assert count == 44 + len(complement) + gains - losses


def test_rearrangements_distinguish_deletion_extent_and_duplication_orientation() -> None:
	rearrangements = import_from_repo_path(f"{FOLDER}/cyto_rearrangement_karyotypes.py")
	_, choices, answer = rearrangements.question_data("del", ("5",), ("q13", "q13"), 5)
	assert visible_text(answer) == "an interstitial deletion within 5q13"
	assert "a terminal deletion from 5q13 to the end of the long arm" in map(visible_text, choices)
	_, choices, answer = rearrangements.question_data("dup", ("1",), ("p31", "p34"), 2)
	assert visible_text(answer) == "a tandem duplication from 1p34 to 1p31 in the reverse orientation"
	assert "a tandem duplication from 1p34 to 1p31 in the original orientation" in map(visible_text, choices)
	stem, _, answer = rearrangements.question_data("rob", ("13", "21"), ("q10", "q10"), 5)
	assert visible_text(stem).startswith("45,") and "rob(13;21)(q10;q10)" in visible_text(stem)
	assert visible_text(answer) == "a Robertsonian translocation joining the long arms of chromosomes 13 and 21"


@pytest.mark.parametrize("event", [
	"inv(16)(p13)", "inv(2)(p13p23)", "del(5)(q33q13)", "dup(1)(p34)", "rob(9;22)(q10;q10)",
])
def test_reject_incomplete_or_invalid_rearrangements(event: str) -> None:
	with pytest.raises(ValueError):
		cyto_notation_lib.parse_karyotype(f"46,XX,{event}")
