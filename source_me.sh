# source_me.sh - shell environment for running this repo's Python.
# Usage: source source_me.sh && python3 ...
# This is a bash script sourced into your shell, not run directly.

# Require bash: the checks below and the repo's tab-indented shell style are
# bash-specific. Fail loudly rather than misbehave under another shell.
set | grep -q '^BASH_VERSION=' || echo "use bash for your shell"
set | grep -q '^BASH_VERSION=' || exit 1

# Source ~/.bashrc FIRST, before any repo-specific environment extension below.
# ~/.bashrc applies local shell setup (PATH, etc.) and resets some variables --
# it clears PYTHONPATH (verified). Anything that sets PYTHONPATH must run after
# this line, or ~/.bashrc would wipe it.
source ~/.bashrc || return 1

# Python runtime defaults: unbuffered stdout/stderr, and no .pyc/__pycache__
# files written on import.
export PYTHONUNBUFFERED=1
export PYTHONDONTWRITEBYTECODE=1

# Must come after sourcing ~/.bashrc, which clears PYTHONPATH.
REPO_ROOT="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)" || return 1
PYTHONPATH_PROPOSED="$REPO_ROOT"

# Use the required sibling QTI checkout.
QTI_ROOT="${REPO_ROOT%/*}/qti-package-maker"
[[ -d "$QTI_ROOT/qti_package_maker" ]] || {
	printf 'Missing QTI package directory: %s\n' "$QTI_ROOT/qti_package_maker" >&2
	unset REPO_ROOT QTI_ROOT PYTHONPATH_PROPOSED
	return 1
}
PYTHONPATH_PROPOSED="$PYTHONPATH_PROPOSED:$QTI_ROOT"
unset QTI_ROOT

# Add the shared library folders from this checkout.
for LIBRARY_DIR in \
	"$REPO_ROOT/problems/biochemistry-problems/PUBCHEM" \
	"$REPO_ROOT/problems/biostatistics-problems" \
	"$REPO_ROOT/problems/chi_square" \
	"$REPO_ROOT/problems/inheritance-problems" \
	"$REPO_ROOT/problems/inheritance-problems/chromosome_visuals" \
	"$REPO_ROOT/problems/inheritance-problems/gene_mapping" \
	"$REPO_ROOT/problems/inheritance-problems/large_crosses" \
	"$REPO_ROOT/problems/inheritance-problems/pedigrees" \
	"$REPO_ROOT/problems/inheritance-problems/phylogenetic_trees" \
	"$REPO_ROOT/problems/molecular_biology-problems"
do
	[[ -d "$LIBRARY_DIR" ]] || {
		printf 'Missing library directory: %s\n' "$LIBRARY_DIR" >&2
		unset REPO_ROOT LIBRARY_DIR PYTHONPATH_PROPOSED
		return 1
	}
	PYTHONPATH_PROPOSED="$PYTHONPATH_PROPOSED:$LIBRARY_DIR"
done
unset REPO_ROOT LIBRARY_DIR

export JUNKPATH="/Users/vosslab/nsh/junk-drawer"
PYTHONPATH_PROPOSED=$("$JUNKPATH/cleanpath.py" --separator ':' \
	--path "$PYTHONPATH_PROPOSED${PYTHONPATH:+:$PYTHONPATH}") || {
	unset PYTHONPATH_PROPOSED
	return 1
}
export PYTHONPATH="$PYTHONPATH_PROPOSED"
unset PYTHONPATH_PROPOSED
