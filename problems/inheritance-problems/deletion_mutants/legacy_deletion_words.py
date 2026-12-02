#!/usr/bin/env python3
"""Generate legacy word-based deletion mapping questions with uncovered-gene lists."""

import deletion_mutant_words


if __name__ == '__main__':
	deletion_mutant_words.main(evidence_format='gene-list')
