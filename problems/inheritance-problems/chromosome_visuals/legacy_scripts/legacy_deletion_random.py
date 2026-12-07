#!/usr/bin/env python3
"""Generate legacy deletion mapping questions with uncovered-gene lists."""

import pathlib
import importlib
import sys


if __name__ == '__main__':
	sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
	deletionlib = importlib.import_module('chromosome_lib.deletionlib')
	legacydeletionlib = importlib.import_module('chromosome_lib.legacydeletionlib')
	legacydeletionlib.write_bank(deletionlib.generate_random_gene_order,
		deletionlib.generate_random_mc_distractors, english_word=False)
