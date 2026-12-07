#!/usr/bin/env python3
"""Generate legacy deletion mapping questions with uncovered-gene lists."""

import deletion_mutant_random


if __name__ == '__main__':
	deletion_mutant_random.main(evidence_format='gene-list')
