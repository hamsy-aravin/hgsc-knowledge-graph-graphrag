"""
Shared filesystem paths for the evaluation package.

PROJECT_ROOT and OUTPUT_DIR were previously redefined identically in
run_benchmark.py, create_review_table.py, fill_review_decisions.py,
master_table.py and inspect_question.py. They are centralised here so
there is a single source of truth for where evaluation artefacts live.
"""

# ------------------------------------------------------------------
# SHARED CONSTANTS MODULE
# Imported by every other evaluation/ script for consistent path definitions.
# ------------------------------------------------------------------

from pathlib import Path

# ------------------------------------------------------------------
# PROJECT AND OUTPUT PATHS
# Resolves the project root and the evaluation/outputs folder.
# ------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "evaluation" / "outputs"
