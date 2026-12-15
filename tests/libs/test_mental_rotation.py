"""Verify that mental rotation presents a distinct pose for each object."""

import itertools
import random

import lib_test_utils


def bend_directions(cubes: tuple) -> tuple:
	"""Trace the cube chain from either endpoint using face adjacency."""
	neighbors = {point: [other for other in cubes if sum(abs(a - b) for a, b in zip(point, other)) == 1]
		for point in cubes}
	sequences = []
	for endpoint in (point for point in cubes if len(neighbors[point]) == 1):
		seen = {endpoint}
		point = endpoint
		steps = []
		while len(seen) < len(cubes):
			next_point, = (other for other in neighbors[point] if other not in seen)
			steps.append(tuple(b - a for a, b in zip(point, next_point)))
			seen.add(next_point)
			point = next_point
		sequences.append(tuple(step for step, _ in itertools.groupby(steps)))
	return min(sequences)


def test_mental_rotation_target_and_choices_have_distinct_poses(monkeypatch) -> None:
	module = lib_test_utils.import_from_repo_path('problems/bonus-problems/mental_rotation.py')
	# This draw previously gave the key and a distractor the same bend directions.
	monkeypatch.setattr(module, 'random', random.Random(2))
	reference, choices, _ = module.make_puzzle()
	assert len(choices) == 4
	assert len({bend_directions(cubes) for cubes in [reference, *choices]}) == 5
