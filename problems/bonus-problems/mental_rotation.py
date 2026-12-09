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
	"""Enumerate the 24 signed axis permutations with determinant +1."""
	views = []
	for axes in itertools.permutations(range(3)):
		inversions = sum(axes[i] > axes[j] for i in range(3) for j in range(i + 1, 3))
		for signs in itertools.product((-1, 1), repeat=3):
			if (-1) ** inversions * math.prod(signs) != 1:
				continue
			turned = tuple(tuple(signs[i] * point[axes[i]] for i in range(3)) for point in points)
			# The camera direction in the object's frame distinguishes depth from picture-plane turns.
			camera = tuple(signs[axes.index(i)] for i in range(3))
			views.append((normalize(turned), camera))
	return views


#============================================
def rotation_key(points: tuple) -> tuple:
	"""Canonical geometry under translation and proper rotations only."""
	key = min(view for view, _ in rotated_views(points))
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
		depth_turns = [view for view, camera in view_sets[0]
			if camera != reference_camera and view != reference]
		if not depth_turns:
			continue
		objects = [random.choice(depth_turns)]
		objects += [random.choice(views)[0] for views in view_sets[1:]]
		correct = objects[0]
		random.shuffle(objects)
		answer_index = objects.index(correct)
		return reference, objects, answer_index
	raise RuntimeError('Could not construct a visible, unambiguous mental rotation puzzle')


#============================================
def project(point: tuple) -> tuple:
	"""Orthographic isometric projection looking from positive XYZ toward the origin."""
	x, y, z = point
	result = ((x - y) * math.sqrt(3) / 2, (x + y) / 2 - z)
	return result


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
def render_svg(reference: tuple, objects: list) -> str:
	"""Compose one reference and a two-by-two choice panel for screen and print."""
	all_objects = [reference] + objects
	bounds = [projected_bounds(cubes) for cubes in all_objects]
	scale = min(28, *(min(194 / (x1-x0), 140 / (y1-y0)) for x0, y0, x1, y1 in bounds))
	result = '<svg xmlns="http://www.w3.org/2000/svg" width="660px" height="370px" '
	result += 'viewBox="0 0 660 370" role="img" aria-labelledby="puzzle-title puzzle-description">'
	result += '<title id="puzzle-title">Mental rotation puzzle</title>'
	result += '<desc id="puzzle-description">Reference at left; objects A and B above C and D '
	result += 'at right. Equal cubes, orthographic isometric projection, grayscale faces.</desc>'
	# Geometry records the figure parameters without exposing answer roles or transformations.
	result += '<metadata>' + json.dumps({'cubes': all_objects}) + '</metadata>'
	result += '<rect width="660" height="370" fill="#fff"/>'
	result += '<g font-family="Atkinson Hyperlegible Next, sans-serif" font-size="18" '
	result += 'font-weight="bold" text-anchor="middle" fill="#111">'
	result += '<text x="110" y="92">Reference</text>'
	for index, letter in enumerate('ABCD'):
		x, y = 330 + (index % 2) * 220, 24 + (index // 2) * 185
		result += f'<text x="{x}" y="{y}">{letter}</text>'
	result += '</g>'
	result += render_object(reference, 'reference-object', (110, 205), scale)
	for index, cubes in enumerate(objects):
		center = (330 + (index % 2) * 220, 104 + (index // 2) * 185)
		result += render_object(cubes, f'object-{index}', center, scale)
	result += '</svg>'
	return result


#============================================
def get_question_text(svg: str) -> str:
	encoded = base64.b64encode(svg.encode('ascii')).decode('ascii')
	text = f'<p><img src="data:image/svg+xml;base64,{encoded}" '
	text += 'alt="Reference cube object and four candidate objects labeled A through D"/></p>'
	text += '<p>You may rotate the rigid objects in any direction. A mirror reflection '
	text += 'is a different object. Which one of objects A-D matches the reference '
	text += 'after rotation?</p>'
	return text


#============================================
def write_question(N: int, args: argparse.Namespace) -> object:
	reference, objects, answer_index = make_puzzle()
	text = get_question_text(render_svg(reference, objects))
	choices = [f'Object {letter}' for letter in 'ABCD']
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
