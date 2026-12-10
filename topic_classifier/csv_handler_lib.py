"""Read existing bbq_control CSVs and write bbq_control-format result CSVs."""

# Standard Library
import os
import csv
import glob

#============================================
def read_existing_assignments(csv_dir: str) -> dict:
	"""Read all bbq_control CSV files into a unified assignments dict.

	Args:
		csv_dir: path to bbq_control/ directory containing task CSVs

	Returns:
		dict mapping a normalized row identity to an assignment dict. Subject and
		topic are part of the identity so valid multi-subject rows never overwrite
		each other.
	"""
	assignments = {}
	csv_pattern = os.path.join(csv_dir, "*.csv")
	for csv_path in sorted(glob.glob(csv_pattern)):
		file_assignments = _read_single_csv(csv_path)
		assignments.update(file_assignments)
	return assignments

#============================================
def _read_single_csv(csv_path: str) -> dict:
	"""Read a single bbq_control CSV file.

	Args:
		csv_path: path to a single CSV file

	Returns:
		dict mapping script path to assignment dict
	"""
	assignments = {}
	with open(csv_path, "r") as f:
		reader = csv.reader(f)
		header = next(reader)
		# Strip whitespace from header
		header = [col.strip() for col in header]
		expected_subject = ["subject", "topic", "script", "flags", "input", "notes"]
		if header not in (expected_subject, expected_subject + ["section"]):
			print(f"WARNING: unexpected header in {csv_path}: {header}")
			return assignments

		for row in reader:
			# Skip empty rows
			if not row or all(cell.strip() == "" for cell in row):
				continue
			# Pad short rows
			while len(row) < 6:
				row.append("")
			subject = row[0].strip()
			topic = row[1].strip()
			script = row[2].strip()
			flags = row[3].strip()
			input_file = row[4].strip()
			notes = row[5].strip()

			# Skip special entries like YMATCH
			if not script.startswith("{bp_root}"):
				continue

			entry = {
				"subject": subject,
				"topic": topic,
				"flags": flags,
				"input": input_file,
				"notes": notes,
			}
			# Preserve each subject/chapter assignment for this concrete variant.
			key = f"{script}|{flags}|{input_file}|{subject}|{topic}"
			assignments[key] = entry
	return assignments

#============================================
def get_script_path_from_key(key: str) -> str:
	"""Extract script path from an assignment key.

	Args:
		key: assignment key in format 'script_path|flags'

	Returns:
		script path portion
	"""
	script_path = key.split("|")[0]
	return script_path

#============================================
def get_variants_for_script(assignments: dict, script_path: str) -> list:
	"""Enumerate (flags, input) variants assigned to a script in the CSVs.

	Args:
		assignments: output of read_existing_assignments()
		script_path: relative path under problems/ (e.g.
			'problems/biochemistry-problems/carbs/classify_Haworth.py')

	Returns:
		list of dicts with 'flags' and 'input' keys. If the script has no
		matching CSV rows, returns a single empty variant so callers always
		have at least one work unit.
	"""
	# Convert the relative path into the {bp_root}/... form used as the
	# script portion of assignment keys
	bp_root_path = "{bp_root}/" + script_path.replace("problems/", "", 1)
	variants = []
	seen_variants = set()
	for key, entry in assignments.items():
		entry_script = get_script_path_from_key(key)
		if entry_script != bp_root_path:
			continue
		variant_key = (entry["flags"], entry["input"])
		if variant_key in seen_variants:
			continue
		seen_variants.add(variant_key)
		variant = {
			"flags": entry["flags"],
			"input": entry["input"],
		}
		variants.append(variant)
	if not variants:
		variants = [{"flags": "", "input": ""}]
	return variants

#============================================
def get_existing_assignment(
	assignments: dict,
	script: str,
	flags: str,
	input_file: str,
	subject: str,
) -> dict | None:
	"""Return an existing assignment for one concrete variant and subject."""
	for key, entry in assignments.items():
		if get_script_path_from_key(key) != script:
			continue
		if entry["flags"] != flags or entry["input"] != input_file:
			continue
		if entry["subject"] == subject:
			return entry
	return None

#============================================
def get_examples_for_subject(assignments: dict, subject: str, limit: int = 5) -> list:
	"""Get few-shot examples for a given subject from existing assignments.

	Args:
		assignments: output of read_existing_assignments()
		subject: subject name to filter by (e.g. 'biochemistry')
		limit: max number of examples to return

	Returns:
		list of dicts with script, topic, flags keys
	"""
	examples = []
	for key, entry in assignments.items():
		if entry["subject"] != subject:
			continue
		script_path = get_script_path_from_key(key)
		example = {
			"script": script_path,
			"topic": entry["topic"],
			"flags": entry["flags"],
		}
		examples.append(example)
		if len(examples) >= limit:
			break
	return examples

#============================================
def get_cross_subject_examples(assignments: dict, limit: int = 5) -> list:
	"""Get few-shot examples across all subjects for stage 1 classification.

	Picks one example per subject to avoid bias.

	Args:
		assignments: output of read_existing_assignments()
		limit: max total examples

	Returns:
		list of dicts with script, subject, topic keys
	"""
	# Collect one example per subject
	seen_subjects = set()
	examples = []
	for key, entry in assignments.items():
		subject = entry["subject"]
		if subject in seen_subjects:
			continue
		seen_subjects.add(subject)
		script_path = get_script_path_from_key(key)
		example = {
			"script": script_path,
			"subject": subject,
			"topic": entry["topic"],
		}
		examples.append(example)
		if len(examples) >= limit:
			break
	return examples

#============================================
def write_result_csvs(results: list, output_dir: str) -> list:
	"""Write classification results as per-subject CSV files.

	All results are collected first, then written in one pass per subject.

	Args:
		results: list of dicts with keys: script, subject, topic, flags, input, notes, status
		output_dir: directory to write CSV files into

	Returns:
		list of written file paths
	"""
	os.makedirs(output_dir, exist_ok=True)

	# Group results by subject
	by_subject = {}
	for result in results:
		# Only write classified results, not review-flagged
		if result.get("status") != "classified":
			continue
		subject = result["subject"]
		if subject not in by_subject:
			by_subject[subject] = []
		by_subject[subject].append(result)

	written_files = []
	for subject, entries in sorted(by_subject.items()):
		# Sort entries by topic for readability
		entries.sort(key=lambda e: e["topic"])
		filename = f"{subject}_tasks.csv"
		filepath = os.path.join(output_dir, filename)
		_write_single_csv(filepath, entries)
		written_files.append(filepath)

	return written_files

#============================================
def _write_single_csv(filepath: str, entries: list) -> None:
	"""Write a single bbq_control-format CSV file.

	Args:
		filepath: output file path
		entries: list of result dicts
	"""
	with open(filepath, "w", newline="") as f:
		writer = csv.writer(f)
		writer.writerow(["subject", "topic", "script", "flags", "input", "notes"])
		for entry in entries:
			subject = entry.get("subject", "")
			writer.writerow([
				subject,
				entry["topic"],
				entry.get("script", ""),
				entry.get("flags", ""),
				entry.get("input", ""),
				entry.get("notes", ""),
			])

#============================================
if __name__ == '__main__':
	# Quick test: read existing assignments
	csv_dir = "/Users/vosslab/nsh/PROBLEMS/biology-problems-website/bbq_control"
	assignments = read_existing_assignments(csv_dir)
	print(f"Loaded {len(assignments)} assignments from {csv_dir}")

	# Show subject distribution
	subjects = {}
	for key, entry in assignments.items():
		subject = entry["subject"]
		subjects[subject] = subjects.get(subject, 0) + 1
	for subject, count in sorted(subjects.items()):
		print(f"  {subject}: {count} scripts")

	# Show cross-subject examples
	print("\nCross-subject examples:")
	examples = get_cross_subject_examples(assignments)
	for ex in examples:
		print(f"  {ex['subject']}/{ex['topic']}: {ex['script']}")
