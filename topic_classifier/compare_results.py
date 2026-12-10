#!/usr/bin/env python3

"""Compare topic classifier results across multiple LLM model runs.

Auto-discovers results-*/ directories and reports where models agree or
disagree on subject and topic assignments. Outputs a rich terminal summary
and an XLSX workbook with colored disagreement tables.
"""

# Standard Library
import os
import csv
import glob
import argparse

# PIP3 modules
import openpyxl
import openpyxl.styles
import openpyxl.utils
import rich.console
import rich.table

# local repo modules
import topic_classifier.metadata_loader_lib as metadata_loader

console = rich.console.Console(highlight=False)

#============================================
def parse_args() -> argparse.Namespace:
	"""Parse command-line arguments."""
	parser = argparse.ArgumentParser(
		description="Compare topic classifier results across multiple model runs.",
	)
	parser.add_argument(
		'-b', '--base-dir', dest='base_dir', type=str,
		default=None,
		help="Base directory containing results-*/ folders (default: topic_classifier/)",
	)
	parser.add_argument(
		'-o', '--output', dest='output_xlsx', type=str,
		default=None,
		help="Output XLSX path (default: output/comparison_results.xlsx)",
	)
	parser.add_argument(
		'-c', '--csv-output-dir', dest='csv_output_dir', type=str,
		default=None,
		help="Override output dir for agreed_tasks CSVs (default: ./agreed_tasks/ in CWD)",
	)
	args = parser.parse_args()
	return args

#============================================
def load_results_dir(dir_path: str) -> dict:
	"""Read all *_tasks.csv files from one results directory.

	A script may appear in two subject CSVs (dual-subject classification).
	The returned value is a set of (subject, topic) pairs per script so that
	a second subject row does not silently overwrite the first.

	Args:
		dir_path: path to a results-*/ directory

	Returns:
		dict mapping script path to a set of (subject, topic) tuples
	"""
	assignments = {}
	# Skip non-classification files
	skip_files = {"llm_errors.csv", "no_bbq_file.csv"}
	csv_pattern = os.path.join(dir_path, "*_tasks.csv")
	for csv_path in sorted(glob.glob(csv_pattern)):
		basename = os.path.basename(csv_path)
		if basename in skip_files:
			continue
		with open(csv_path, "r") as f:
			reader = csv.reader(f)
			# Skip header row
			next(reader)
			for row in reader:
				if not row or all(cell.strip() == "" for cell in row):
					continue
				# Pad short rows
				while len(row) < 3:
					row.append("")
				subject = row[0].strip()
				topic = row[1].strip()
				script = row[2].strip()
				if not script:
					continue
				# Use a set so dual-subject scripts accumulate both pairs
				if script not in assignments:
					assignments[script] = set()
				assignments[script].add((subject, topic))
	return assignments

#============================================
def load_all_results(base_dir: str) -> dict:
	"""Discover and load all results-*/ directories.

	Args:
		base_dir: directory containing results-*/ folders

	Returns:
		dict mapping model name to {script: set of (subject, topic) pairs} dict
	"""
	all_results = {}
	pattern = os.path.join(base_dir, "results-*/")
	for dir_path in sorted(glob.glob(pattern)):
		if not os.path.isdir(dir_path):
			continue
		# Extract model name from directory name
		dir_name = os.path.basename(dir_path.rstrip("/"))
		model_name = dir_name.replace("results-", "")
		assignments = load_results_dir(dir_path)
		if assignments:
			all_results[model_name] = assignments
			console.print(f"  Loaded [bold]{model_name}[/bold]: {len(assignments)} scripts")
	return all_results

#============================================
def get_all_scripts(all_results: dict) -> set:
	"""Collect all unique script paths across all models.

	Args:
		all_results: output of load_all_results()

	Returns:
		set of script paths
	"""
	scripts = set()
	for assignments in all_results.values():
		scripts.update(assignments.keys())
	return scripts

#============================================
def load_known_overlaps(csv_path: str) -> dict:
	"""Read known_overlaps.csv into a lookup dict.

	Args:
		csv_path: path to known_overlaps.csv

	Returns:
		dict mapping script path to set of (subject, topic) tuples
	"""
	overlaps = {}
	if not os.path.isfile(csv_path):
		return overlaps
	with open(csv_path, "r") as f:
		reader = csv.DictReader(f)
		for row in reader:
			script = row["script"].strip()
			subject = row["subject"].strip()
			topic = row["topic"].strip()
			if script not in overlaps:
				overlaps[script] = set()
			overlaps[script].add((subject, topic))
	return overlaps

#============================================
def pairs_to_label(pairs: set) -> str:
	"""Render a set of (subject, topic) pairs as a stable sorted string.

	Single pair: 'biochemistry:translation'
	Multiple pairs (sorted for determinism): 'biochemistry:translation;molecular_biology:translation'

	Args:
		pairs: set of (subject, topic) tuples

	Returns:
		sorted, semicolon-joined 'subject:topic' tokens
	"""
	tokens = sorted(f"{subj}:{tp}" for subj, tp in pairs)
	joined = ";".join(tokens)
	return joined


#============================================
def find_disagreements(all_results: dict, known_overlaps: dict = None) -> dict:
	"""Compare classifications across models.

	Each model's assignment for a script is now a set of (subject, topic)
	pairs (supporting dual-subject classification). Agreement requires exact
	set equality across all models that have the script.

	Args:
		all_results: output of load_all_results()
		known_overlaps: output of load_known_overlaps(), or None

	Returns:
		dict with keys: subject_agree, topic_agree, subject_disagree,
		topic_disagree, unique_scripts, known_overlap. Each is a list.
	"""
	if known_overlaps is None:
		known_overlaps = {}
	models = sorted(all_results.keys())
	all_scripts = sorted(get_all_scripts(all_results))

	subject_agree = []
	topic_agree = []
	subject_disagree = []
	topic_disagree = []
	unique_scripts = []
	known_overlap = []

	for script in all_scripts:
		# Collect assignments (sets of pairs) per model for this script
		present_in = {}
		for model in models:
			if script in all_results[model]:
				# all_results[model][script] is a set of (subject, topic) pairs
				present_in[model] = all_results[model][script]

		# Script not in all models
		if len(present_in) < len(models):
			unique_scripts.append({
				"script": script,
				"assignments": present_in,
				"missing_from": [m for m in models if m not in present_in],
			})
			# Still compare among models that have it
			if len(present_in) < 2:
				continue

		# Agreement = exact set equality of (subject, topic) pairs across all models
		pair_sets = list(present_in.values())
		all_agree = all(ps == pair_sets[0] for ps in pair_sets[1:])

		if all_agree:
			# Full agreement: store a sorted label for the agreed pair set
			agreed_pairs = pair_sets[0]
			pair_label = pairs_to_label(agreed_pairs)
			if len(agreed_pairs) == 1:
				# Single-pair agreement: populate legacy subject/topic fields
				(subject, topic) = next(iter(agreed_pairs))
			else:
				# Multi-pair agreement: use label as subject, empty topic
				subject = pair_label
				topic = ""
			topic_agree.append({
				"script": script,
				"subject": subject,
				"topic": topic,
				"pairs": agreed_pairs,
			})
			subject_agree.append(script)
		else:
			# Disagreement: determine whether the difference crosses subjects
			# Flatten all pairs across models to check subject-level spread
			all_subjects = set(subject for ps in pair_sets for subject, _topic in ps)

			# Check if all pairs across all models are in known overlaps
			valid_set = known_overlaps.get(script, set())
			all_known = bool(valid_set) and all(
					(subject, topic) in valid_set
					for ps in pair_sets
					for subject, topic in ps
			)
			if all_known:
				known_overlap.append({
					"script": script,
					"assignments": present_in,
					"valid_assignments": valid_set,
				})
			elif len(all_subjects) > 1:
				# Disagreement spans subjects
				subject_disagree.append({
					"script": script,
					"assignments": present_in,
				})
			else:
				# Same subject(s), different topics or different pair sets
				topic_disagree.append({
					"script": script,
					"assignments": present_in,
				})

	results = {
		"subject_agree": subject_agree,
		"topic_agree": topic_agree,
		"subject_disagree": subject_disagree,
		"topic_disagree": topic_disagree,
		"unique_scripts": unique_scripts,
		"known_overlap": known_overlap,
	}
	return results

#============================================
def print_overview_table(all_results: dict) -> None:
	"""Print per-model subject distribution table.

	Args:
		all_results: output of load_all_results()
	"""
	models = sorted(all_results.keys())

	# Collect all subjects; each value in assignments is a set of (subject, topic) pairs
	all_subjects = set()
	for assignments in all_results.values():
		for pairs in assignments.values():
			for subject, _topic in pairs:
				all_subjects.add(subject)

	table = rich.table.Table(title="Scripts per Subject by Model")
	table.add_column("Subject", style="bold")
	for model in models:
		table.add_column(model, justify="right")

	for subject in sorted(all_subjects):
		row = [subject]
		for model in models:
			# Count scripts (not pairs) that have at least one pair with this subject
			count = sum(
				1 for pairs in all_results[model].values()
				if any(pair_subject == subject for pair_subject, _topic in pairs)
			)
			row.append(str(count))
		table.add_row(*row)

	# Total row
	total_row = ["[bold]TOTAL[/bold]"]
	for model in models:
		total_row.append(f"[bold]{len(all_results[model])}[/bold]")
	table.add_row(*total_row)

	console.print()
	console.print(table)

#============================================
def print_agreement_summary(disagreements: dict, total_scripts: int) -> None:
	"""Print summary counts of agreement and disagreement.

	Args:
		disagreements: output of find_disagreements()
		total_scripts: total unique scripts across all models
	"""
	n_topic_agree = len(disagreements["topic_agree"])
	n_subject_disagree = len(disagreements["subject_disagree"])
	n_topic_disagree = len(disagreements["topic_disagree"])
	n_unique = len(disagreements["unique_scripts"])
	n_known = len(disagreements["known_overlap"])

	console.print()
	console.print("[bold]Agreement Summary[/bold]")
	console.print(f"  Total unique scripts: {total_scripts}")
	console.print(f"  Full agreement (subject + topic): [green]{n_topic_agree}[/green]")
	console.print(f"  Known overlaps (all valid): [blue]{n_known}[/blue]")
	console.print(f"  Subject disagreements: [red]{n_subject_disagree}[/red]")
	console.print(f"  Topic disagreements (same subject): [yellow]{n_topic_disagree}[/yellow]")
	console.print(f"  Not in all models: [cyan]{n_unique}[/cyan]")

#============================================
def print_subject_disagreements(disagreements: dict, models: list, topic_lookup: dict) -> None:
	"""Print table of scripts with subject-level disagreements.

	Args:
		disagreements: output of find_disagreements()
		models: sorted list of model names
		topic_lookup: output of build_topic_lookup()
	"""
	items = disagreements["subject_disagree"]
	if not items:
		console.print("\n[green]No subject-level disagreements.[/green]")
		return

	table = rich.table.Table(title=f"Subject Disagreements ({len(items)} scripts)", show_lines=True)
	table.add_column("Script", style="bold")
	for model in models:
		table.add_column(model, min_width=22)

	for item in items:
		# Shorten script path for display
		script_short = _shorten_script_path(item["script"])
		row = [script_short]
		for model in models:
			if model in item["assignments"]:
				# assignments[model] is a set of (subject, topic) pairs
				pairs = item["assignments"][model]
				labels = [
					format_assignment(subject, topic, topic_lookup)
					for subject, topic in sorted(pairs)
				]
				cell_text = "; ".join(labels)
				row.append(f"[red]{cell_text}[/red]")
			else:
				row.append("[dim]---[/dim]")
		table.add_row(*row)

	console.print()
	console.print(table)

#============================================
def print_topic_disagreements(disagreements: dict, models: list, topic_lookup: dict) -> None:
	"""Print table of scripts with topic-level disagreements.

	Args:
		disagreements: output of find_disagreements()
		models: sorted list of model names
		topic_lookup: output of build_topic_lookup()
	"""
	items = disagreements["topic_disagree"]
	if not items:
		console.print("\n[green]No topic-level disagreements.[/green]")
		return

	table = rich.table.Table(title=f"Topic Disagreements ({len(items)} scripts)", show_lines=True)
	table.add_column("Script", style="bold")
	for model in models:
		table.add_column(model, min_width=22)

	for item in items:
		script_short = _shorten_script_path(item["script"])
		row = [script_short]
		for model in models:
			if model in item["assignments"]:
				# assignments[model] is a set of (subject, topic) pairs
				pairs = item["assignments"][model]
				parts = []
				for subject, topic in sorted(pairs):
					topic_name = topic_lookup.get((subject, topic), "")
					parts.append(f"{subject}/[yellow]{topic} {topic_name}[/yellow]")
				row.append("; ".join(parts))
			else:
				row.append("[dim]---[/dim]")
		table.add_row(*row)

	console.print()
	console.print(table)

#============================================
def print_unique_scripts(disagreements: dict, models: list, topic_lookup: dict) -> None:
	"""Print scripts that appear in only some models.

	Args:
		disagreements: output of find_disagreements()
		models: sorted list of model names
		topic_lookup: output of build_topic_lookup()
	"""
	items = disagreements["unique_scripts"]
	if not items:
		console.print("\n[green]All scripts present in all models.[/green]")
		return

	table = rich.table.Table(title=f"Scripts Not in All Models ({len(items)} scripts)", show_lines=True)
	table.add_column("Script", style="bold")
	for model in models:
		table.add_column(model, min_width=22)

	for item in items:
		script_short = _shorten_script_path(item["script"])
		row = [script_short]
		for model in models:
			if model in item["assignments"]:
				# assignments[model] is a set of (subject, topic) pairs
				pairs = item["assignments"][model]
				labels = [
					format_assignment(subject, topic, topic_lookup)
					for subject, topic in sorted(pairs)
				]
				row.append("; ".join(labels))
			else:
				row.append("[dim]missing[/dim]")
		table.add_row(*row)

	console.print()
	console.print(table)

#============================================
def build_topic_lookup() -> dict:
	"""Build a lookup dict mapping (subject, topic_id) to topic name.

	Returns:
		dict mapping (subject, topic_id) tuples to topic name strings,
		e.g. {("biochemistry", "topic01"): "Life Molecules", ...}
	"""
	all_indexes = metadata_loader.load_all_indexes()
	lookup = {}
	for subject, data in all_indexes.items():
		for topic in data["topics"]:
			key = (subject, topic["topic_id"])
			lookup[key] = topic["name"]
	return lookup

#============================================
def format_assignment(subject: str, topic: str, topic_lookup: dict) -> str:
	"""Format a subject/topic assignment with the topic title.

	Args:
		subject: subject name like 'biochemistry'
		topic: topic id like 'topic07'
		topic_lookup: output of build_topic_lookup()

	Returns:
		formatted string like 'biochemistry/topic07 Enzymes'
	"""
	topic_name = topic_lookup.get((subject, topic), "")
	if topic_name:
		result = f"{subject}/{topic} {topic_name}"
	else:
		result = f"{subject}/{topic}"
	return result

#============================================
def _shorten_script_path(script: str) -> str:
	"""Shorten a script path for CLI display.

	Args:
		script: full script path from CSV

	Returns:
		shortened path with 'problems/' prefix and '-problems' folder suffix removed
	"""
	clean = script
	if clean.startswith("problems/"):
		clean = clean[len("problems/"):]
	clean = clean.replace("-problems/", "/", 1)
	return clean

#============================================
def split_script_path(script: str) -> tuple:
	"""Split a script path into folder and basename.

	Args:
		script: script path like 'inheritance-problems/blood_type_mother.py'

	Returns:
		(folder, basename) tuple
	"""
	# Strip leading 'problems/' prefix and '-problems' folder suffix
	clean = script
	if clean.startswith("problems/"):
		clean = clean[len("problems/"):]
	# Remove the '-problems/' part from folder names like 'inheritance-problems/'
	clean = clean.replace("-problems/", "/", 1)
	folder = os.path.dirname(clean)
	basename = os.path.basename(clean)
	return (folder, basename)

#============================================
def auto_size_columns(ws: openpyxl.worksheet.worksheet.Worksheet) -> None:
	"""Auto-size all columns in a worksheet based on content width.

	Args:
		ws: openpyxl worksheet
	"""
	for col_cells in ws.columns:
		max_length = 0
		col_letter = openpyxl.utils.get_column_letter(col_cells[0].column)
		for cell in col_cells:
			cell_len = len(str(cell.value)) if cell.value else 0
			if cell_len > max_length:
				max_length = cell_len
		# Add padding
		adjusted_width = min(max_length + 3, 50)
		ws.column_dimensions[col_letter].width = adjusted_width

#============================================
def write_xlsx(all_results: dict, disagreements: dict, output_path: str, topic_lookup: dict) -> None:
	"""Write comparison results to a multi-sheet XLSX workbook.

	Args:
		all_results: output of load_all_results()
		disagreements: output of find_disagreements()
		output_path: path for the output XLSX file
		topic_lookup: output of build_topic_lookup()
	"""
	os.makedirs(os.path.dirname(output_path), exist_ok=True)
	models = sorted(all_results.keys())

	# Define fill colors
	header_fill = openpyxl.styles.PatternFill(start_color="4472C4", fill_type="solid")
	header_font = openpyxl.styles.Font(bold=True, color="FFFFFF")
	bold_font = openpyxl.styles.Font(bold=True)
	green_fill = openpyxl.styles.PatternFill(start_color="92D050", fill_type="solid")
	red_fill = openpyxl.styles.PatternFill(start_color="FF6B6B", fill_type="solid")
	yellow_fill = openpyxl.styles.PatternFill(start_color="FFD966", fill_type="solid")
	cyan_fill = openpyxl.styles.PatternFill(start_color="9BC2E6", fill_type="solid")
	gray_fill = openpyxl.styles.PatternFill(start_color="D9D9D9", fill_type="solid")

	wb = openpyxl.Workbook()

	# --- Sheet 1: Overview ---
	ws_overview = wb.active
	ws_overview.title = "Overview"
	# Collect all subjects; each assignments value is a set of (subject, topic) pairs
	all_subjects = set()
	for assignments in all_results.values():
		for pairs in assignments.values():
			for subject, _topic in pairs:
				all_subjects.add(subject)
	# Write headers
	overview_headers = ["Subject"] + models
	for col_idx, header in enumerate(overview_headers, 1):
		cell = ws_overview.cell(row=1, column=col_idx, value=header)
		cell.fill = header_fill
		cell.font = header_font
	# Write subject rows
	row_num = 2
	for subject in sorted(all_subjects):
		ws_overview.cell(row=row_num, column=1, value=subject)
		for col_idx, model in enumerate(models, 2):
			# Count scripts with at least one pair in this subject
			count = sum(
				1 for pairs in all_results[model].values()
				if any(pair_subject == subject for pair_subject, _topic in pairs)
			)
			ws_overview.cell(row=row_num, column=col_idx, value=count)
		row_num += 1
	# Total row
	total_cell = ws_overview.cell(row=row_num, column=1, value="TOTAL")
	total_cell.font = bold_font
	for col_idx, model in enumerate(models, 2):
		cell = ws_overview.cell(row=row_num, column=col_idx, value=len(all_results[model]))
		cell.font = bold_font
	auto_size_columns(ws_overview)

	# --- Sheet 2: Agreement Summary ---
	ws_summary = wb.create_sheet("Agreement Summary")
	total_scripts = len(get_all_scripts(all_results))
	blue_fill = openpyxl.styles.PatternFill(start_color="6699FF", fill_type="solid")
	summary_rows = [
		("Total unique scripts", total_scripts, None),
		("Full agreement (subject + topic)", len(disagreements["topic_agree"]), green_fill),
		("Known overlaps (all valid)", len(disagreements["known_overlap"]), blue_fill),
		("Subject disagreements", len(disagreements["subject_disagree"]), red_fill),
		("Topic disagreements (same subject)", len(disagreements["topic_disagree"]), yellow_fill),
		("Not in all models", len(disagreements["unique_scripts"]), cyan_fill),
	]
	# Headers
	for col_idx, header in enumerate(["Metric", "Count"], 1):
		cell = ws_summary.cell(row=1, column=col_idx, value=header)
		cell.fill = header_fill
		cell.font = header_font
	for row_idx, (label, count, fill) in enumerate(summary_rows, 2):
		ws_summary.cell(row=row_idx, column=1, value=label)
		count_cell = ws_summary.cell(row=row_idx, column=2, value=count)
		if fill:
			count_cell.fill = fill
	auto_size_columns(ws_summary)

	# --- Sheet 3: Agreements ---
	ws_agree = wb.create_sheet("Agreements")
	agree_headers = ["Folder", "Script", "Subject/Topic"]
	for col_idx, header in enumerate(agree_headers, 1):
		cell = ws_agree.cell(row=1, column=col_idx, value=header)
		cell.fill = header_fill
		cell.font = header_font
	for row_idx, item in enumerate(disagreements["topic_agree"], 2):
		folder, basename = split_script_path(item["script"])
		ws_agree.cell(row=row_idx, column=1, value=folder)
		ws_agree.cell(row=row_idx, column=2, value=basename)
		# item["pairs"] is a set of (subject, topic); render as sorted labels
		labels = [
			format_assignment(subject, topic, topic_lookup)
			for subject, topic in sorted(item["pairs"])
		]
		cell_value = "; ".join(labels)
		cell = ws_agree.cell(row=row_idx, column=3, value=cell_value)
		cell.fill = green_fill
	auto_size_columns(ws_agree)

	# --- Sheet 4: Known Overlaps ---
	ws_overlaps = wb.create_sheet("Known Overlaps")
	overlap_headers = ["Folder", "Script", "Valid Assignments"]
	for col_idx, header in enumerate(overlap_headers, 1):
		cell = ws_overlaps.cell(row=1, column=col_idx, value=header)
		cell.fill = header_fill
		cell.font = header_font
	for row_idx, item in enumerate(disagreements["known_overlap"], 2):
		folder, basename = split_script_path(item["script"])
		ws_overlaps.cell(row=row_idx, column=1, value=folder)
		ws_overlaps.cell(row=row_idx, column=2, value=basename)
		# List all valid assignments
		valid_labels = []
		for subject, topic in sorted(item["valid_assignments"]):
			valid_labels.append(format_assignment(subject, topic, topic_lookup))
		cell = ws_overlaps.cell(row=row_idx, column=3, value=" | ".join(valid_labels))
		cell.fill = blue_fill
	auto_size_columns(ws_overlaps)

	# --- Sheet 5: Subject Disagreements ---
	ws_subject = wb.create_sheet("Subject Disagreements")
	_write_disagreement_sheet(
		ws_subject, disagreements["subject_disagree"], models,
		header_fill, header_font, red_fill, gray_fill, topic_lookup,
	)

	# --- Sheet 4: Topic Disagreements ---
	ws_topic = wb.create_sheet("Topic Disagreements")
	_write_disagreement_sheet(
		ws_topic, disagreements["topic_disagree"], models,
		header_fill, header_font, yellow_fill, gray_fill, topic_lookup,
	)

	# --- Sheet 5: Missing Scripts ---
	ws_missing = wb.create_sheet("Missing Scripts")
	_write_disagreement_sheet(
		ws_missing, disagreements["unique_scripts"], models,
		header_fill, header_font, cyan_fill, gray_fill, topic_lookup,
	)

	wb.save(output_path)
	console.print(f"\n[bold]Wrote XLSX to[/bold] {output_path}")

#============================================
def _find_majority_value(assignments: dict) -> str:
	"""Find the most common subject/topic value among model assignments.

	Args:
		assignments: dict mapping model to a set of (subject, topic) pairs

	Returns:
		most common sorted pair-label string (pairs_to_label output)
	"""
	# Count occurrences of each pair-set rendered as a sorted label
	counts = {}
	for pairs in assignments.values():
		key = pairs_to_label(pairs)
		counts[key] = counts.get(key, 0) + 1
	# Return the most common label
	majority = max(counts, key=counts.get)
	return majority

#============================================
def _write_disagreement_sheet(
	ws: openpyxl.worksheet.worksheet.Worksheet,
	items: list,
	models: list,
	header_fill: openpyxl.styles.PatternFill,
	header_font: openpyxl.styles.Font,
	disagree_fill: openpyxl.styles.PatternFill,
	missing_fill: openpyxl.styles.PatternFill,
	topic_lookup: dict,
) -> None:
	"""Write a disagreement sheet with folder/script columns and colored cells.

	Args:
		ws: openpyxl worksheet to write to
		items: list of disagreement dicts with 'script' and 'assignments' keys
		models: sorted list of model names
		header_fill: fill style for header row
		header_font: font style for header row
		disagree_fill: fill style for disagreeing cells
		missing_fill: fill style for missing cells
		topic_lookup: output of build_topic_lookup()
	"""
	# Write headers
	headers = ["Folder", "Script"] + models
	for col_idx, header in enumerate(headers, 1):
		cell = ws.cell(row=1, column=col_idx, value=header)
		cell.fill = header_fill
		cell.font = header_font

	if not items:
		ws.cell(row=2, column=1, value="(none)")
		auto_size_columns(ws)
		return

	for row_idx, item in enumerate(items, 2):
		folder, basename = split_script_path(item["script"])
		ws.cell(row=row_idx, column=1, value=folder)
		ws.cell(row=row_idx, column=2, value=basename)

		# Determine majority value for highlighting outliers
		majority = _find_majority_value(item["assignments"])

		for col_idx, model in enumerate(models, 3):
			if model in item["assignments"]:
				# assignments[model] is a set of (subject, topic) pairs
				pairs = item["assignments"][model]
				# Build sorted label for majority comparison
				compare_key = pairs_to_label(pairs)
				labels = [
					format_assignment(subject, topic, topic_lookup)
					for subject, topic in sorted(pairs)
				]
				cell_value = "; ".join(labels)
				cell = ws.cell(row=row_idx, column=col_idx, value=cell_value)
				# Highlight cells that differ from majority
				if compare_key != majority:
					cell.fill = disagree_fill
			else:
				cell = ws.cell(row=row_idx, column=col_idx, value="missing")
				cell.fill = missing_fill

	auto_size_columns(ws)

#============================================
def _to_bp_root(script: str) -> str:
	"""Normalize a script path for run_bbq_tasks.py consumption.

	Args:
		script: path from a results-*/ CSV or a bbq_control task CSV.
			Accepted forms:
			- 'problems/<subject>-problems/foo.py' (or with leading './')
			- '{bp_root}/<subject>-problems/foo.py'
			- '{bp_mcs}/<dir>/foo.yml' (alias for multiple_choice_statements)
			- '{bp_match}/<dir>/foo.yml' (alias for matching_sets)
			- '{bp_order}/<dir>/foo.yml' (alias for ordering)

	Returns:
		path with the leading prefix expanded to '{bp_root}/...'.
		Folder aliases expand to their subdirectories under '{bp_root}'.
	"""
	# Strip leading './' for paths like './problems/foo.py'
	clean = script.strip()
	if clean.startswith("./"):
		clean = clean[2:]
	# Expand bp_mcs alias to canonical {bp_root}/multiple_choice_statements/
	if clean.startswith("{bp_mcs}/"):
		tail = clean[len("{bp_mcs}/"):]
		return "{bp_root}/multiple_choice_statements/" + tail
	# Expand bp_match alias to canonical {bp_root}/matching_sets/
	if clean.startswith("{bp_match}/"):
		tail = clean[len("{bp_match}/"):]
		return "{bp_root}/matching_sets/" + tail
	if clean.startswith("{bp_order}/"):
		tail = clean[len("{bp_order}/"):]
		return "{bp_root}/ordering/" + tail
	# Already normalized - return unchanged
	if clean.startswith("{bp_root}/"):
		return clean
	# Rewrite exact 'problems/' prefix
	if clean.startswith("problems/"):
		return "{bp_root}/" + clean[len("problems/"):]
	# Anything else is unexpected - fail loudly
	raise ValueError(f"unexpected script path: {script!r}")


# Simple asserts for _to_bp_root alias handling
assert _to_bp_root("problems/foo-problems/x.py") == "{bp_root}/foo-problems/x.py"
assert _to_bp_root("{bp_root}/foo-problems/x.py") == "{bp_root}/foo-problems/x.py"
assert _to_bp_root("{bp_mcs}/dir/x.yml") == "{bp_root}/multiple_choice_statements/dir/x.yml"
assert _to_bp_root("{bp_match}/dir/x.yml") == "{bp_root}/matching_sets/dir/x.yml"


#============================================
def _to_alias(script: str) -> str:
	"""Inverse of _to_bp_root: prefer {bp_mcs}/{bp_match} aliases.

	Args:
		script: a path already normalized to {bp_root}/... form (the
			form produced by _to_bp_root).

	Returns:
		The same path, but with {bp_root}/multiple_choice_statements/
		collapsed to {bp_mcs}/ and {bp_root}/matching_sets/ collapsed
		to {bp_match}/. Any other {bp_root}/... path is returned
		unchanged. This produces the form expected by bbq_control
		task CSVs so values can be copy-pasted directly.
	"""
	mcs_prefix = "{bp_root}/multiple_choice_statements/"
	match_prefix = "{bp_root}/matching_sets/"
	if script.startswith(mcs_prefix):
		return "{bp_mcs}/" + script[len(mcs_prefix):]
	if script.startswith(match_prefix):
		return "{bp_match}/" + script[len(match_prefix):]
	return script


# Simple asserts for _to_alias
assert _to_alias("{bp_root}/multiple_choice_statements/x/y.yml") == "{bp_mcs}/x/y.yml"
assert _to_alias("{bp_root}/matching_sets/x/y.yml") == "{bp_match}/x/y.yml"
assert _to_alias("{bp_root}/genetics-problems/foo.py") == "{bp_root}/genetics-problems/foo.py"

#============================================
def _subject_filename(subject: str) -> str:
	"""Build a deterministic per-subject CSV filename.

	Args:
		subject: subject key like 'biochemistry'

	Returns:
		filename like 'biochemistry_tasks.csv'
	"""
	key = subject.strip().lower().replace(" ", "_").replace("-", "_")
	if not key:
		raise ValueError("empty subject name")
	return f"{key}_tasks.csv"

#============================================
def _collect_agreed_rows(disagreements: dict) -> list:
	"""Build a deduplicated, sorted list of agreed task rows.

	Args:
		disagreements: output of find_disagreements()

	Returns:
		list of dict rows with keys subject, topic, script, flags, input, notes.
		Rows are unique on (subject, topic, script) and sorted by that same key.
	"""
	# Track unique (subject, topic, normalized_script) triples.
	triples = set()

	# Full agreements - one row per agreed (subject, topic) pair
	for item in disagreements["topic_agree"]:
		if "pairs" not in item or "script" not in item:
			raise KeyError(f"topic_agree item missing required keys: {item!r}")
		normalized = _to_bp_root(item["script"])
		for subject, topic in item["pairs"]:
			triples.add((subject, topic, normalized))

	# Known overlaps - one row per valid (subject, topic) pair
	for item in disagreements["known_overlap"]:
		if "script" not in item or "valid_assignments" not in item:
			raise KeyError(f"known_overlap item missing required keys: {item!r}")
		normalized = _to_bp_root(item["script"])
		# Coerce to sorted list of tuples for deterministic ordering
		pairs = sorted(list(item["valid_assignments"]))
		for subject, topic in pairs:
			triples.add((subject, topic, normalized))

	# Convert to dict rows and sort deterministically
	rows = []
	for subject, topic, script in sorted(triples):
		rows.append({
			"subject": subject,
			"topic": topic,
			"script": script,
			"flags": "",
			"input": "",
			"notes": "",
		})
	return rows

#============================================
def write_agreed_task_csvs(disagreements: dict, output_dir: str) -> None:
	"""Write per-subject agreed_tasks CSVs for run_bbq_tasks.py.

	Args:
		disagreements: output of find_disagreements()
		output_dir: directory to write <subject>_tasks.csv files into
	"""
	os.makedirs(output_dir, exist_ok=True)
	rows = _collect_agreed_rows(disagreements)

	# Group by subject, preserving the global sort within each group
	grouped = {}
	for row in rows:
		grouped.setdefault(row["subject"], []).append(row)

	fieldnames = ["subject", "topic", "script", "flags", "input", "notes"]
	total = 0
	file_count = 0
	# Iterate subjects in sorted order for deterministic file-write order
	for subject in sorted(grouped.keys()):
		filename = _subject_filename(subject)
		out_path = os.path.join(output_dir, filename)
		subject_rows = grouped[subject]
		with open(out_path, "w", newline="") as f:
			writer = csv.DictWriter(f, fieldnames=fieldnames)
			writer.writeheader()
			for row in subject_rows:
				writer.writerow(row)
		n = len(subject_rows)
		total += n
		file_count += 1
		console.print(f"wrote {filename}: {n} rows")
	console.print(f"wrote {file_count} subject CSVs, {total} rows total -> {output_dir}")

#============================================
def main():
	"""Main entry point."""
	args = parse_args()

	if args.base_dir:
		base_dir = args.base_dir
	else:
		base_dir = os.path.join(metadata_loader.get_repo_root(), "topic_classifier")

	# Default output XLSX
	if args.output_xlsx:
		output_xlsx = args.output_xlsx
	else:
		output_xlsx = os.path.join(base_dir, "output", "comparison_results.xlsx")

	console.print("[bold]Loading topic indexes...[/bold]")
	topic_lookup = build_topic_lookup()

	console.print("[bold]Loading results directories...[/bold]")
	all_results = load_all_results(base_dir)

	if len(all_results) < 2:
		console.print("[red]Need at least 2 results directories to compare.[/red]")
		return

	models = sorted(all_results.keys())
	all_scripts = get_all_scripts(all_results)

	# Print overview
	print_overview_table(all_results)

	# Load known overlaps
	overlaps_path = os.path.join(base_dir, "known_overlaps.csv")
	known_overlaps = load_known_overlaps(overlaps_path)
	if known_overlaps:
		console.print(f"  Loaded [bold]{len(known_overlaps)}[/bold] known overlap scripts")

	# Find and report disagreements
	disagreements = find_disagreements(all_results, known_overlaps)
	print_agreement_summary(disagreements, len(all_scripts))
	print_subject_disagreements(disagreements, models, topic_lookup)
	print_topic_disagreements(disagreements, models, topic_lookup)
	print_unique_scripts(disagreements, models, topic_lookup)

	# Write XLSX
	write_xlsx(all_results, disagreements, output_xlsx, topic_lookup)

	# Write per-subject agreed_tasks CSVs for run_bbq_tasks.py.
	# Default to CWD so outputs land next to wherever the user invoked the
	# tool, rather than inside the topic_classifier package directory.
	csv_dir = args.csv_output_dir or os.path.join(os.getcwd(), "agreed_tasks")
	write_agreed_task_csvs(disagreements, csv_dir)

#============================================
if __name__ == '__main__':
	main()
