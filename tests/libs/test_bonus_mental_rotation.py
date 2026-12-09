"""A reflected object must never be keyed as a rigid rotation."""

import re
import json
import base64
import random
import argparse
import xml.etree.ElementTree

import lib_test_utils


SCRIPT = 'problems/bonus-problems/mental_rotation.py'


def normalized(points: tuple) -> tuple:
	minimum = tuple(min(point[axis] for point in points) for axis in range(3))
	result = tuple(sorted(tuple(point[i] - minimum[i] for i in range(3)) for point in points))
	return result


def quarter_turn_orbit(points: tuple) -> set:
	"""Independent oracle: close the orbit under x and y quarter turns."""
	seen = {normalized(points)}
	pending = list(seen)
	while pending:
		current = pending.pop()
		for turned in (
			tuple((x, -z, y) for x, y, z in current),
			tuple((z, y, -x) for x, y, z in current),
		):
			key = normalized(turned)
			if key not in seen:
				seen.add(key)
				pending.append(key)
	return seen


def test_rotation_equality_excludes_reflection_and_allows_translation() -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	shape = module.cube_chain((1, 2, 3, 2), 1)
	orbit = quarter_turn_orbit(shape)
	translated_turn = tuple((z + 7, y - 4, -x + 2) for x, y, z in shape)
	reflected = tuple((-x, y, z) for x, y, z in shape)
	assert normalized(translated_turn) in orbit
	assert normalized(reflected) not in orbit
	assert module.rotation_key(shape) == module.rotation_key(translated_turn)
	assert module.rotation_key(shape) != module.rotation_key(reflected)


def test_generated_key_matches_exactly_one_displayed_object(monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module, 'random', random.Random(417))
	for _ in range(12):
		reference, objects, answer_index = module.make_puzzle()
		orbit = quarter_turn_orbit(reference)
		assert [i for i, obj in enumerate(objects) if normalized(obj) in orbit] == [answer_index]
		assert len({len(obj) for obj in [reference] + objects}) == 1
		orbits = [quarter_turn_orbit(obj) for obj in objects]
		assert len({min(group) for group in orbits}) == len(objects)
		# A single connected chain has two endpoints and all other cubes have degree two.
		for obj in [reference] + objects:
			degrees = [sum(sum(abs(a - b) for a, b in zip(cube, other)) == 1
				for other in obj) for cube in obj]
			assert sorted(degrees) == [1, 1] + [2] * (len(obj) - 2)


def test_svg_contains_the_same_geometry_that_was_keyed(monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module, 'random', random.Random(903))
	item = module.write_question(1, argparse.Namespace())
	assert len(item.choices_list) == 4
	assert all('data:image/svg+xml;base64,' in choice for choice in item.choices_list)
	encoded = re.search(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)', item.question_text)[1]
	root = xml.etree.ElementTree.fromstring(base64.b64decode(encoded))
	namespace = {'svg': 'http://www.w3.org/2000/svg'}
	metadata = json.loads(root.find('svg:metadata', namespace).text)
	reference, *objects = metadata['cubes']
	orbit = quarter_turn_orbit(tuple(tuple(point) for point in reference))
	matches = [i for i, obj in enumerate(objects) if normalized(obj) in orbit]
	assert matches == [item.answer_index]
	ids = [element.attrib['id'] for element in root.iter() if 'id' in element.attrib]
	assert len(ids) == len(set(ids))
	assert root.find('svg:title', namespace).text
	assert root.find('svg:desc', namespace).text
