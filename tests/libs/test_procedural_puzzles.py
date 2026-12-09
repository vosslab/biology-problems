"""Verify procedural puzzle keys using independent finite searches."""

# Standard Library
import collections
import heapq
import itertools

# Pip Modules
import pytest

# Local Repo Modules
import lib_test_utils


SCRIPT = 'problems/bonus-problems/procedural_puzzles.py'


#============================================
def test_sock_and_glove_guarantees_by_inventory_search(monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module.random, 'randint', lambda low, high: 3)
	text, answer = module.sock_pairs()
	safe = [sum(draw) for draw in itertools.product(range(21), repeat=3)
		if sum(count // 2 for count in draw) < 3]
	assert answer == max(safe) + 1
	assert 'No sock may be used in two pairs' in text
	draws = iter((2, 2, 4, 5, 5, 4))
	monkeypatch.setattr(module.random, 'randint', lambda low, high: next(draws))
	text, answer = module.matching_gloves()
	safe = [sum(draw) for draw in itertools.product(range(5), range(6), range(6), range(5))
		if min(draw[0], draw[1]) + min(draw[2], draw[3]) < 2]
	assert answer == max(safe) + 1
	assert 'a left and a right glove of the same color' in text


#============================================
@pytest.mark.parametrize('limit', (12, 13))
def test_divisibility_guarantee_by_all_subsets(limit: int, monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module.random, 'randint', lambda low, high: limit)
	text, answer = module.divisor_cards()
	maximum_safe = 0
	for bits in range(1 << limit):
		chosen = [value + 1 for value in range(limit) if bits & (1 << value)]
		if all(right % left for left, right in itertools.combinations(chosen, 2)):
			maximum_safe = max(maximum_safe, len(chosen))
	assert answer == maximum_safe + 1
	assert f'1 through {limit}' in text


#============================================
def test_sum_guarantee_includes_the_middle_singleton(monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module.random, 'randint', lambda low, high: 8)
	text, answer = module.sum_cards()
	safe = {frozenset()}
	for value in range(1, 18):
		additional = {subset | {value} for subset in safe if 18 - value not in subset}
		safe.update(additional)
	assert answer == max(len(subset) for subset in safe) + 1
	assert 'add to 18?' in text


#============================================
def test_nugget_orders_against_shortest_paths_over_residues() -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	for packs in module.PACK_SETS:
		modulus = min(packs)
		distances = [float('inf')] * modulus
		distances[0] = 0
		pending = [(0, 0)]
		while pending:
			total, residue = heapq.heappop(pending)
			if total != distances[residue]:
				continue
			for pack in packs:
				new_total = total + pack
				new_residue = new_total % modulus
				if new_total < distances[new_residue]:
					distances[new_residue] = new_total
					heapq.heappush(pending, (new_total, new_residue))
		assert module.largest_impossible_order(packs) == max(distances) - modulus
	assert module.largest_impossible_order((6, 9, 20)) == 43


#============================================
@pytest.mark.parametrize('chickens', (0, 3, 4, 5))
def test_river_crossings_against_safe_state_search(chickens: int, monkeypatch: object) -> None:
	module = lib_test_utils.import_from_repo_path(SCRIPT)
	monkeypatch.setattr(module.random, 'choice', lambda options: chickens == 0)
	monkeypatch.setattr(module.random, 'randint', lambda low, high: chickens)
	text, answer = module.river_crossing()
	items = 3 if chickens == 0 else chickens + 1
	capacity = 1 if chickens == 0 else 2
	conflicts = [(1, 2), (2, 3)] if chickens == 0 else [(1, i + 2) for i in range(chickens)]
	goal = (1 << (items + 1)) - 1
	pending = collections.deque([(0, 0)])
	seen = {0}
	while pending:
		state, crossings = pending.popleft()
		if state == goal:
			assert answer == crossings
			break
		farmer_side = state & 1
		available = [i for i in range(1, items + 1) if (state >> i) & 1 == farmer_side]
		loads = itertools.chain.from_iterable(
			itertools.combinations(available, count) for count in range(capacity + 1))
		for passengers in loads:
			next_state = state ^ 1
			for passenger in passengers:
				next_state ^= 1 << passenger
			if any(((next_state >> a) & 1) == ((next_state >> b) & 1) != (next_state & 1)
					for a, b in conflicts):
				continue
			if next_state not in seen:
				seen.add(next_state)
				pending.append((next_state, crossings + 1))
	else:
		pytest.fail('The generated river puzzle has no safe solution')
	assert 'Count return trips too' in text
