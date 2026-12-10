# Standard Library
import os
import pathlib
import collections.abc

# Third-Party Modules
import yaml
import pytest

# Local Repo Modules
import bptools
import file_utils


REPO_ROOT = pathlib.Path(file_utils.get_repo_root())


#============================================
def _iter_repo_yaml_files() -> collections.abc.Iterator[pathlib.Path]:
	for directory in (REPO_ROOT / "data", REPO_ROOT / "problems"):
		for pattern in ("*.yml", "*.yaml"):
			yield from directory.rglob(pattern)


_YAML_FILES = sorted(_iter_repo_yaml_files(), key=lambda p: str(p))

_SAFE_LOAD_ONLY = {
	"data/pubchem_molecules_data.yml",
}


#============================================
@pytest.mark.parametrize("yaml_path", _YAML_FILES)
def test_repo_yaml_files_parse(yaml_path: pathlib.Path) -> None:
	rel_path = yaml_path.relative_to(REPO_ROOT).as_posix()
	if rel_path in _SAFE_LOAD_ONLY:
		with open(yaml_path, "r", encoding="utf-8") as handle:
			try:
				list(yaml.safe_load_all(handle))
			except yaml.YAMLError as exc:
				msg = f"YAML parse error in {yaml_path}: {exc}"
				mark = getattr(exc, "problem_mark", None)
				if mark is not None:
					msg = f"{msg} (line {mark.line + 1}, column {mark.column + 1})"
				pytest.fail(msg)
		return

	try:
		bptools.readYamlFile(os.fspath(yaml_path))
	except Exception as exc:
		msg = f"YAML parse error in {yaml_path}: {exc}"
		pytest.fail(msg)
