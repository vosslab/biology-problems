#!/usr/bin/env python3
"""Generate legacy deletion mapping questions with uncovered-gene lists."""

import importlib
import sys

import bptools


if __name__ == '__main__':
	visuals_dir = bptools.get_repo_path('problems', 'inheritance-problems', 'chromosome_visuals')
	sys.path.insert(0, visuals_dir)
	deletionlib = importlib.import_module('chromosome_lib.deletionlib')
	legacydeletionlib = importlib.import_module('chromosome_lib.legacydeletionlib')
	legacydeletionlib.write_bank(deletionlib.generate_random_gene_order,
		deletionlib.generate_random_mc_distractors, english_word=False)
