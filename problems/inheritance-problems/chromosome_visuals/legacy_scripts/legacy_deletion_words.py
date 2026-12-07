#!/usr/bin/env python3
"""Generate legacy word-based deletion mapping questions with uncovered-gene lists."""

import pathlib
import importlib
import sys


if __name__ == '__main__':
	sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
	deletionwordlib = importlib.import_module('chromosome_lib.deletionwordlib')
	legacydeletionlib = importlib.import_module('chromosome_lib.legacydeletionlib')
	legacydeletionlib.write_bank(deletionwordlib.generate_gene_order,
		deletionwordlib.generate_mc_distractors, english_word=True)
