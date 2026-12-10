#!/usr/bin/env python3
"""Generate legacy word-based deletion mapping questions with uncovered-gene lists."""

import importlib
import sys

import bptools


if __name__ == '__main__':
	visuals_dir = bptools.get_repo_path('problems', 'inheritance-problems', 'chromosome_visuals')
	sys.path.insert(0, visuals_dir)
	deletionwordlib = importlib.import_module('chromosome_lib.deletionwordlib')
	legacydeletionlib = importlib.import_module('chromosome_lib.legacydeletionlib')
	legacydeletionlib.write_bank(deletionwordlib.generate_gene_order,
		deletionwordlib.generate_mc_distractors, english_word=True)
