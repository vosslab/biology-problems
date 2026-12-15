#!/usr/bin/env python3
"""Generate original Shepard-Metzler-style cube-chain rotation puzzles."""

# Standard Library
import json
import math
import base64
import random
import argparse
import itertools

# local repo modules
import bptools


#============================================
def cube_chain(lengths: tuple, final_sign: int) -> tuple:
	"""Construct four straight runs with three perpendicular bends in unit cubes."""
	points = [(0, 0, 0)]
	directions = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (final_sign, 0, 0))
	for length, direction in zip(lengths, directions):
		for _ in range(length):
			point = tuple(points[-1][axis] + direction[axis] for axis in range(3))
			points.append(point)
	result = tuple(points)
	return result


#============================================
def normalize(points: tuple) -> tuple:
	"""Remove translation without changing scale, orientation, or handedness."""
	minimum = tuple(min(point[axis] for point in points) for axis in range(3))
	result = tuple(sorted(tuple(point[i] - minimum[i] for i in range(3)) for point in points))
	return result


#============================================
def rotated_views(points: tuple) -> list:
	"""Enumerate the 24 proper rotations while preserving the chain's traversal order."""
	views = []
	for axes in itertools.permutations(range(3)):
		inversions = sum(axes[i] > axes[j] for i in range(3) for j in range(i + 1, 3))
		for signs in itertools.product((-1, 1), repeat=3):
			if (-1) ** inversions * math.prod(signs) != 1:
				continue
			turned = tuple(tuple(signs[i] * point[axes[i]] for i in range(3)) for point in points)
			# The camera direction in the object's frame distinguishes depth from picture-plane turns.
			camera = tuple(signs[axes.index(i)] for i in range(3))
			views.append((turned, camera))
	return views


#============================================
def rotation_key(points: tuple) -> tuple:
	"""Canonical geometry under translation and proper rotations only."""
	key = min(normalize(view) for view, _ in rotated_views(points))
	return key


#============================================
def visible_faces(cube: tuple, cubes: tuple) -> list:
	"""Return camera-facing exposed faces, with corners in consistent XYZ axes."""
	x, y, z = cube
	faces = [
		((1, 0, 0), ((x+1, y, z), (x+1, y+1, z), (x+1, y+1, z+1), (x+1, y, z+1))),
		((0, 1, 0), ((x, y+1, z), (x+1, y+1, z), (x+1, y+1, z+1), (x, y+1, z+1))),
		((0, 0, 1), ((x, y, z+1), (x+1, y, z+1), (x+1, y+1, z+1), (x, y+1, z+1))),
	]
	exposed = []
	for normal, corners in faces:
		neighbor = tuple(cube[i] + normal[i] for i in range(3))
		if neighbor not in cubes:
			exposed.append((normal, corners))
	return exposed


#============================================
def all_cubes_visible(cubes: tuple) -> bool:
	"""Require an unobstructed exposed face center on every cube along the camera ray."""
	for cube in cubes:
		visible = False
		for _, corners in visible_faces(cube, cubes):
			center = tuple(sum(point[i] for point in corners) / 4 for i in range(3))
			blocked = False
			for other in cubes:
				if other == cube:
					continue
				# Slab intersections along the ray center + t * (1, 1, 1), t > 0.
				enter = max(other[i] - center[i] for i in range(3))
				exit_at = min(other[i] + 1 - center[i] for i in range(3))
				if exit_at > max(enter, 0):
					blocked = True
					break
			if not blocked:
				visible = True
				break
		if not visible:
			return False
	return True


#============================================
def project_lattice(point: tuple) -> tuple:
	"""Project to integer screen coordinates before scaling the two axes."""
	x, y, z = point
	return x - y, x + y - 2 * z


#============================================
def projected_view_keys(path: tuple) -> tuple:
	"""Identify the visible bend sequence and occupied cube positions."""
	projected = [project_lattice(point) for point in path]
	steps = ((bx - ax, by - ay) for (ax, ay), (bx, by) in itertools.pairwise(projected))
	directions = tuple(step for step, _ in itertools.groupby(steps))
	# Comparing from either endpoint also catches the same pose with the arms reversed.
	reversed_directions = tuple((-dx, -dy) for dx, dy in reversed(directions))
	orientation = min(directions, reversed_directions)
	left, top = map(min, zip(*projected))
	positions = tuple(sorted((x - left, y - top) for x, y in projected))
	return orientation, positions


#============================================
def make_puzzle() -> tuple:
	"""Draw a reference and three distinct error-derived distractors of equal cube count."""
	for _ in range(100):
		lengths = (random.randint(1, 3), random.randint(2, 3),
			random.randint(2, 3), random.randint(1, 3))
		if not 7 <= sum(lengths) <= 10:
			continue
		final_sign = random.choice((-1, 1))
		shape = cube_chain(lengths, final_sign)
		# error: treats a mirror reflection as a rotation.
		mirror = tuple((-x, y, z) for x, y, z in shape)
		# error: rotates only the terminal arm instead of the whole rigid object.
		bent = cube_chain(lengths, -final_sign)
		# error: matches the overall outline but moves a bend by one cube.
		shifted = cube_chain((lengths[0] + 1, lengths[1] - 1, *lengths[2:]), final_sign)
		shapes = [shape, mirror, bent, shifted]
		if random.choice((False, True)):
			shapes = [tuple((-x, y, z) for x, y, z in obj) for obj in shapes]
		if len({rotation_key(obj) for obj in shapes}) != len(shapes):
			continue
		view_sets = [[(view, camera) for view, camera in rotated_views(obj)
			if all_cubes_visible(view)] for obj in shapes]
		if not all(view_sets):
			continue
		reference, reference_camera = random.choice(view_sets[0])
		orientation, positions = projected_view_keys(reference)
		used_orientations = {orientation}
		used_positions = {positions}
		objects = []
		for index, views in enumerate(view_sets):
			candidates = []
			for view, camera in views:
				if index == 0 and camera == reference_camera:
					continue
				orientation, positions = projected_view_keys(view)
				if orientation not in used_orientations and positions not in used_positions:
					candidates.append((view, orientation, positions))
			if not candidates:
				break
			view, orientation, positions = random.choice(candidates)
			objects.append(normalize(view))
			used_orientations.add(orientation)
			used_positions.add(positions)
		if len(objects) != len(view_sets):
			continue
		correct = objects[0]
		random.shuffle(objects)
		answer_index = objects.index(correct)
		return normalize(reference), objects, answer_index
	raise RuntimeError('Could not construct a visible, unambiguous mental rotation puzzle')


#============================================
def project(point: tuple) -> tuple:
	"""Orthographic isometric projection looking from positive XYZ toward the origin."""
	x, y = project_lattice(point)
	return x * math.sqrt(3) / 2, y / 2


#============================================
def projected_bounds(cubes: tuple) -> tuple:
	points = [project(tuple(cube[i] + corner[i] for i in range(3)))
		for cube in cubes for corner in itertools.product((0, 1), repeat=3)]
	bounds = (min(x for x, _ in points), min(y for _, y in points),
		max(x for x, _ in points), max(y for _, y in points))
	return bounds


#============================================
def render_object(cubes: tuple, prefix: str, center: tuple, scale: float) -> str:
	"""Draw exposed cube faces back to front, leaving native editable polygons."""
	x0, y0, x1, y1 = projected_bounds(cubes)
	dx, dy = center[0] - scale * (x0 + x1) / 2, center[1] - scale * (y0 + y1) / 2
	colors = ('#b5b5b5', '#d6d6d6', '#f5f5f5')
	result = f'<g id="{prefix}" stroke="#222" stroke-width="1" stroke-linejoin="round">'
	for index, cube in enumerate(sorted(cubes, key=sum)):
		result += f'<g id="{prefix}-cube-{index}">'
		for normal, corners in visible_faces(cube, cubes):
			points = [project(point) for point in corners]
			coordinates = ' '.join(f'{dx + scale*x:.2f},{dy + scale*y:.2f}' for x, y in points)
			result += f'<polygon fill="{colors[normal.index(1)]}" points="{coordinates}"/>'
		result += '</g>'
	result += '</g>'
	return result


#============================================
def render_svgs(reference: tuple, objects: list) -> list:
	"""Draw separate reference and choice panels at one shared cube scale."""
	all_objects = [reference] + objects
	bounds = [projected_bounds(cubes) for cubes in all_objects]
	scale = min(28, *(min(194 / (x1-x0), 140 / (y1-y0)) for x0, y0, x1, y1 in bounds))
	# Keep the same tight canvas for every object so they print at one scale.
	width = math.ceil(max(x1 - x0 for x0, _, x1, _ in bounds) * scale) + 4
	height = math.ceil(max(y1 - y0 for _, y0, _, y1 in bounds) * scale) + 4
	panels = []
	for index, cubes in enumerate(all_objects):
		label = 'Reference' if index == 0 else 'Candidate'
		panel = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}px" height="{height}px" '
		panel += f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">'
		panel += f'<title id="title">{label} cube object</title>'
		panel += '<desc id="description">Equal cubes in orthographic isometric projection with grayscale faces.</desc>'
		if index == 0:
			panel += '<metadata>' + json.dumps({'cubes': all_objects}) + '</metadata>'
		panel += f'<rect width="{width}" height="{height}" fill="#fff"/>'
		panel += render_object(cubes, 'cube-object', (width / 2, height / 2), scale)
		panels.append(panel + '</svg>')
	return panels


#============================================
def image_html(svg: str, label: str) -> str:
	encoded = base64.b64encode(svg.encode('ascii')).decode('ascii')
	return f'<img src="data:image/svg+xml;base64,{encoded}" alt="{label}"/>'


#============================================
def get_question_text(svg: str) -> str:
	text = '<p>' + image_html(svg, 'Reference cube object') + '</p>'
	text += '<p>You may rotate the rigid objects in any direction. A mirror reflection '
	text += 'is a different object. Which one of objects A-D matches the reference '
	text += 'after rotation?</p>'
	return text


#============================================
def write_question(N: int, args: argparse.Namespace) -> object:
	reference, objects, answer_index = make_puzzle()
	panels = render_svgs(reference, objects)
	text = get_question_text(panels[0])
	choices = [image_html(panel, 'image') for panel in panels[1:]]
	item = bptools.formatBB_MC_Question(N, text, choices, choices[answer_index])
	return item


#============================================
def parse_arguments() -> argparse.Namespace:
	parser = bptools.make_arg_parser(description=__doc__)
	args = parser.parse_args()
	return args


#============================================
def main() -> None:
	args = parse_arguments()
	outfile = bptools.make_outfile('MC')
	bptools.collect_and_write_questions(write_question, args, outfile)


if __name__ == '__main__':
	main()
