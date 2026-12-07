"""Dictionary gene orders and anagram distractors for deletion mapping."""

import random

import bptools
import chromosome_lib.deletionlib as deletionlib


def _word_list(path: str, length: int):
	with open(path, 'r', encoding='ascii') as handle:
		for line in handle:
			word = line.strip().upper()
			if len(word) == length and not word.startswith('#'):
				yield word


def _find_anagram_words(path: str, min_anagrams: int, length: int,
		*, same_initial: bool = False) -> list[str]:
	"""Find distinct-letter words with enough alternatives in the given dictionary."""
	groups: dict[str, list[str]] = {}
	for word in _word_list(path, length):
		if len(set(word)) != length:
			continue
		key = word[0] + ''.join(sorted(word[1:])) if same_initial else ''.join(sorted(word))
		groups.setdefault(key, []).append(word)
	return [word for group in groups.values() if len(group) > min_anagrams for word in group]


def get_gene_word_bank(num_genes: int) -> list[str]:
	"""Prefer familiar words with several plausible anagrams."""
	small_path = bptools.get_repo_data_path('SCOWL-words_with_friends-intersection.txt')
	large_path = bptools.get_repo_data_path('enable2k.txt')
	for min_anagrams in (5, 4, 3, 2):
		words = _find_anagram_words(small_path, min_anagrams, num_genes, same_initial=True)
		if len(words) >= 10:
			return words
		words = _find_anagram_words(small_path, min_anagrams + 1, num_genes)
		if len(words) >= 10:
			return words
	for min_anagrams in (4, 3, 2, 1, 0):
		words = _find_anagram_words(large_path, min_anagrams, num_genes)
		if len(words) >= 10:
			return words
	raise ValueError('Could not find enough candidate words for gene list')


def generate_gene_order(num_genes: int) -> list[str]:
	return list(random.choice(get_gene_word_bank(num_genes)))


def generate_mc_distractors(gene_order: list[str], num_choices: int,
		*, keep_first: bool = False) -> tuple[list[str], str]:
	"""Use other words to model putting the right genes in the wrong positions."""
	answer_word = ''.join(gene_order)
	key = sorted(answer_word)
	path = bptools.get_repo_data_path('enable2k.txt')
	anagram_set = {word for word in _word_list(path, len(answer_word)) if sorted(word) == key}
	anagram_set.discard(answer_word)
	if keep_first:
		anagram_set.discard(answer_word[::-1])
		anagrams = sorted(anagram_set, key=lambda word: (word[0] != answer_word[0], word))
	else:
		anagrams = sorted(anagram_set)
		random.shuffle(anagrams)
	answer = deletionlib.format_choice(gene_order)
	choices = {deletionlib.format_choice(list(word)) for word in anagrams[:num_choices - 1]}
	return sorted(choices | {answer}), answer
