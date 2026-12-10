# Install

Run generators directly from the source checkout. The environment helper makes the shared
`bptools` helpers and the sibling `qti_package_maker` package importable.

## Requirements
- Python 3.12 recommended; other Python 3 versions may work but are not guaranteed.
- Bash with `~/.bashrc` and an executable `/Users/vosslab/nsh/junk-drawer/cleanpath.py`
  for `source_me.sh`.
- A sibling checkout named `qti-package-maker`, which provides the Python package required by
  [bptools.py](../bptools.py).
- Python dependencies listed in [pip_requirements.txt](../pip_requirements.txt)
  (developer extras in [pip_requirements-dev.txt](../pip_requirements-dev.txt)).
- Optional Homebrew packages listed in [Brewfile](../Brewfile).
- Optional sibling repo `local-llm-wrapper` for the `topic_classifier` pipeline.

## Install steps
1. Clone this repository and enter its root directory.
2. Install the repository dependencies:
   - `python3 -m pip install -r pip_requirements.txt`
3. Clone `qti-package-maker` beside this repository and install its dependencies:
   - `git clone https://github.com/vosslab/qti_package_maker.git ../qti-package-maker`
   - `python3 -m pip install -e ../qti-package-maker`
4. Source the environment helper, which adds both checkouts to `PYTHONPATH`:
   - `source source_me.sh`

## Test dependencies

Install the developer requirements when running this repository's test suite:

- `python3 -m pip install -r pip_requirements-dev.txt`

## Verify install
- Run a generator's help to confirm imports resolve:
  - `python3 problems/biochemistry-problems/alpha_helix_h-bonds.py --help`

## Known gaps
- [ ] Confirm supported platforms beyond macOS with Homebrew.
