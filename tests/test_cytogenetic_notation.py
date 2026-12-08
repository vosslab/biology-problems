"""Protect the notation and answer distinctions taught by the cytogenetics generators."""

import re

import pytest
import yaml

from lib_test_utils import import_from_repo_path


FOLDER = "problems/inheritance-problems/cytogenetic_notation"
cytogenetic_lib = import_from_repo_path(f"{FOLDER}/cytogenetic_lib.py")


def test_autosomal_change_follows_sex_chromosomes() -> None:
	assert cytogenetic_lib.karyotype_text(47, "XX", "+21") == "47,XX,+21"
	assert cytogenetic_lib.karyotype_text(45, "XY", "-21") == "45,XY,-21"


@pytest.mark.parametrize("first_division, gametes, failed_structure", [
	(True, [5, 5, 7, 7], "homologous chromosomes"),
	(False, [5, 6, 6, 7], "sister chromatids"),
])
def test_nondisjunction_key_follows_gamete_counts(monkeypatch: pytest.MonkeyPatch,
		first_division: bool, gametes: list[int], failed_structure: str) -> None:
	review = import_from_repo_path(f"{FOLDER}/cytogenetic_review.py")
	monkeypatch.setattr(review.random, "randint", lambda *_: 6)
	monkeypatch.setattr(review.random, "choice", lambda _: first_division)
	stem, _, answer = review.nondisjunction_question()
	assert list(map(int, re.findall(r"\d+", stem))) == [12, *gametes]
	assert failed_structure in answer.lower()
	assert answer.endswith("meiosis I" if first_division else "meiosis II")


def test_count_distractor_is_separate_from_reversing_gain_and_loss() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-disorders.py")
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
	subband = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-sub-band_notation.py")
	band_order = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-band_order.py")
	_, choices, answer = subband.question_data("4q21.23", 5)
	assert answer == "Region 2, band 1, sub-band 2, subdivision 3"
	assert "Region 21, band 2, sub-band 3" in choices
	assert "Region 2, band 1, sub-band 23" in choices
	assert choices.count(answer) == 1

	bands = [(1, 1, "2"), (1, 1, "1"), (1, 1, "3")]
	_, proximal = band_order.band_choices("22", "q", bands, "proximal")
	_, distal = band_order.band_choices("22", "q", bands, "distal")
	assert ">22q11.1<" in proximal
	assert ">22q11.3<" in distal


def test_disorder_choices_exclude_equivalent_mosaic_and_keep_distinct_complement() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-disorders.py")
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


def test_translocation_retains_the_chromosome_breakpoint_pairings() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-disorders.py")
	description = disorders.describe("46,XX,t(9;22)(q34;q11.2)")
	assert "between 9q34 and 22q11.2" in description
	assert disorders.describe("46,XX,t(22;9)(q11.2;q34)") == description
	assert disorders.describe("46,XX,t(9;22)(q11.2;q34)") != description
	assert "between Xp21 and 1q32" in disorders.describe("46,X,t(X;1)(p21;q32)")


def test_parse_inversion_with_a_sex_chromosome_breakpoint() -> None:
	cells = cytogenetic_lib.parse_karyotype("46,Y,inv(X)(p21q24)")
	assert "an inversion from Xp21 to Xq24" in cytogenetic_lib.describe_karyotype(cells)


def test_bundled_karyotypes_follow_mosaic_order_and_count_rules() -> None:
	disorders = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-disorders.py")
	with open(disorders.DATA_FILE, encoding="utf-8") as handle:
		entries = yaml.safe_load(handle)["chromosomal disorders"]
	for entry in entries.values():
		for notation in entry["notation"]:
			cells = cytogenetic_lib.parse_karyotype(notation)
			assert cytogenetic_lib.format_karyotype(cells) == notation
			if len(cells) > 1:
				assert cells[-1][:3] in ((46, "XX", ()), (46, "XY", ()))
				assert all(cell[3] > 0 for cell in cells)
			for count, complement, events, _ in cells:
				gains = sum(event.startswith("+") for event in events)
				losses = sum(event.startswith(("-", "rob(")) for event in events)
				assert count == 44 + len(complement) + gains - losses


def test_rearrangements_distinguish_deletion_extent_and_duplication_orientation() -> None:
	rearrangements = import_from_repo_path(f"{FOLDER}/cytogenetic_notation-rearrangements.py")
	_, choices, answer = rearrangements.question_data("del", ("5",), ("q13", "q13"), 5)
	assert answer == "an interstitial deletion within 5q13"
	assert "a terminal deletion from 5q13 to the end of the long arm" in choices
	_, choices, answer = rearrangements.question_data("dup", ("1",), ("p31", "p34"), 2)
	assert answer == "a tandem duplication from 1p34 to 1p31 in the reverse orientation"
	assert "a tandem duplication from 1p34 to 1p31 in the original orientation" in choices
	stem, _, answer = rearrangements.question_data("rob", ("13", "21"), ("q10", "q10"), 5)
	assert ">45," in stem and "rob(13;21)(q10;q10)" in stem
	assert answer == "a Robertsonian translocation joining the long arms of chromosomes 13 and 21"


@pytest.mark.parametrize("event", [
	"inv(16)(p13)", "inv(2)(p13p23)", "del(5)(q33q13)", "dup(1)(p34)", "rob(9;22)(q10;q10)",
])
def test_reject_incomplete_or_invalid_rearrangements(event: str) -> None:
	with pytest.raises(ValueError):
		cytogenetic_lib.parse_karyotype(f"46,XX,{event}")
