# COMP 5700 Fall 2026 Project

## Project Overview

This project detects changes between versions of the CIS Docker Benchmark security requirements and uses those changes to determine which Hadolint static-analysis rules should be executed against Dockerfiles.

The project has four parts:

1. **Extractor** — Extract key data elements (KDEs) and associated security requirements using `google/gemma-3-1b-it`.
2. **Comparator** — Compare KDE names and requirements between document versions.
3. **Executor** — Map detected changes to Hadolint rules, run Hadolint, and export summarized results to CSV.
4. **Project Packaging** — Provide pinned dependencies, documentation, automated testing, and a PyInstaller executable.

## Team Member

| Name | BannerID | Auburn Email |
|---|---|---|
| Holly Castor | 904240325 | hec0059@auburn.edu |

## Required LLM

Task 1 uses `google/gemma-3-1b-it`.

## Project Structure

- `src/extractor.py` — Task 1 Extractor
- `src/comparator.py` — Task 2 Comparator
- `src/executor.py` — Task 3 Executor
- `tests/` — unit tests
- `PROMPT.md` — zero-shot, few-shot, and chain-of-thought prompts
- `requirements.txt` — pinned Python dependencies
- `outputs/task1/` — Task 1 YAML and LLM outputs
- `outputs/task2/` — Task 2 comparison TEXT outputs
- `outputs/task3/` — Task 3 Hadolint/CSV outputs
- `data/input/` — local CIS Benchmark PDFs

## Task 1 — Extractor

The extractor validates two PDF inputs, creates zero-shot, few-shot, and chain-of-thought prompts, uses `google/gemma-3-1b-it` to identify KDEs, stores KDE-to-requirement mappings in YAML, and records the LLM prompts and outputs.

Required document combinations:

- v0 + v1
- v0 + v2
- v1 + v2
- v1 + v1
- v2 + v2

## Task 2 — Comparator

The comparator loads two KDE YAML files, compares KDE names, and compares the requirements associated with KDEs.

The required no-difference messages are:

`NO DIFFERENCES IN REGARDS TO ELEMENT NAMES`

`NO DIFFERENCES IN REGARDS TO ELEMENT REQUIREMENTS`

## Task 3 — Executor

The executor loads Task 2 TEXT outputs, maps detected changes to Hadolint rules, runs Hadolint on the supplied Dockerfiles, returns a pandas DataFrame, and exports CSV results.

Required CSV columns:

`FilePath,DefaultSeverity,RULEID,COUNT`

Task 3 supports three possible mapping outputs:

- `NO DIFFERENCES FOUND` - No differences between documents.
- `NO MAPPING FOUND` - Differences exist, but no Dockerfile-specific rules map to them.
- Hadolint rule IDs - Differences map to specific rules.

For either of the first two outcomes, Hadolint runs all available rules.
Otherwise, results are restricted to the mapped rules.

### Verified Input Combinations

| Input | Documents | Mapping Result |
|---|---|---|
| 1 | v0 + v1 | NO MAPPING FOUND |
| 2 | v0 + v2 | NO MAPPING FOUND |
| 3 | v1 + v2 | NO MAPPING FOUND |
| 4 | v1 + v1 | NO DIFFERENCES FOUND |
| 5 | v2 + v2 | NO DIFFERENCES FOUND |

All five combinations passed integration checks using existing
Gemma-generated YAML files and a small Dockerfile.

### Full Hadolint Dataset Results

| Metric | Result |
|---|---:|
| Dockerfiles in the dataset | 397,567 |
| Dockerfiles with findings | 328,769 |
| CSV data rows | 1,206,009 |
| Total reported violations | 3,720,668 |
| Error findings | 563,298 |
| Warning findings | 1,801,148 |
| Info findings | 1,336,824 |
| Style findings | 19,398 |
| Execution time | 29.25 minutes |

The CSV passed validation for correct headers, missing values,
duplicate grouped entries, positive counts, and exclusion of
macOS metadata.

The completed CSV is available through Git LFS at
`outputs/task3/hadolint_results.csv`.

All five verified input combinations require all available rules,
so one full dataset scan supplies their Hadolint results.

## Installation

This project uses Python 3.12.

Create and activate a virtual environment:

`python3.12 -m venv comp5700-venv`

`source comp5700-venv/bin/activate`

Install Python dependencies:

`python -m pip install -r requirements.txt`

Hadolint must also be installed and available on the system PATH.

On macOS with Homebrew:

`brew install hadolint`

## Running the Project

Install Git LFS and retrieve the large repository files:

    git lfs install
    git lfs pull

Activate the Python virtual environment and install the pinned
dependencies before running the project.

Obtain access to the required Gemma model on Hugging Face
and authenticate if required:

    hf auth login

Run the Python program:

    python main.py data/input/docker-cis-v0.pdf data/input/docker-cis-v1.pdf --dockerfiles /path/to/dokcerfiles.zip --output-dir outputs/run

Alternatively, use the PyInstaller executable on macOS Apple Silicon:

    ./dist/comp5700-project data/input/docker-cis-v0.pdf data/input/docker-cis-v1.pdf --dockerfiles /path/to/dokcerfiles.zip --output-dir outputs/run

Replace the PDF paths with any of the five required input
combinations and supply the actual Dockerfiles archive path.

Generated outputs are organized into task1, task2, and task3
subdirectories of the selected output directory.

The executable is platform-specific. On other platforms,
use the Python source with the required virtual environment.

## Tests

Run all project tests from the repository root with:

`python -m pytest -q`

The project currently contains 13 unit tests:

- 6 Extractor tests
- 3 Comparator tests
- 4 Executor tests

Task 1 tests use mocked model generation so automated testing does not require downloading the CIS PDFs or Gemma model.

## Automated Testing and Git Pull

The GitHub Actions workflow in `.github/workflows/tests.yml`
automatically executes all 13 unit tests on pushes and pull requests.

GitHub Actions cannot directly detect a local git pull.
To support automatic local testing, this repository provides
an installer for Git post-merge and post-rewrite hooks.

After installing dependencies and activating the virtual environment,
enable the local hooks with:

    python scripts/install_test_hooks.py

The installer preserves existing Git LFS hook content.

After installation, pulls that merge or rebase changes automatically
execute the complete test suite.

Both hooks were independently tested and all 13 tests passed.

Contributors and users who fork the repository must install the
hooks once in their local clone. Pulls that retrieve no changes
may not trigger these hooks.

## Local CIS Benchmark Inputs

The CIS Docker Benchmark PDFs are local project inputs and are excluded from version control.

Expected local files:

- `data/input/docker-cis-v0.pdf` — CIS Docker Benchmark v1.6.0
- `data/input/docker-cis-v1.pdf` — CIS Docker Benchmark v1.7.0
- `data/input/docker-cis-v2.pdf` — CIS Docker Benchmark v1.8.0

## Hadolint

The project was developed with Hadolint 2.15.1.

## Dependencies

Exact Python package versions are pinned in `requirements.txt`.

## Notes

- The required Gemma model is gated on Hugging Face and may require authenticated access.
- Final Task 1 outputs were generated using real Gemma inference.
- CIS Benchmark PDFs are intentionally excluded from the public repository.

- Generated Task 1 and Task 2 outputs are retained locally and are not published in the public repository because they contain CIS-derived requirement text.
- The complete Task 3 CSV is included using Git LFS.
- The original Dockerfiles archive is excluded as permitted by the assignment.
- Task 1 and Task 2 outputs can be regenerated using the supplied CIS PDFs.
- LLM-generated KDE names may vary between inference runs.


## Final Project Verification

All five required benchmark combinations were processed.

| Input | Documents | Requirements (Doc 1 / Doc 2) | Hadolint Mapping |
|---|---|---|---|
| 1 | v0 / v1 | 117 / 117 | NO MAPPING FOUND |
| 2 | v0 / v2 | 117 / 118 | NO MAPPING FOUND |
| 3 | v1 / v2 | 117 / 118 | NO MAPPING FOUND |
| 4 | v1 / v1 | 117 / 117 | NO DIFFERENCES FOUND |
| 5 | v2 / v2 | 118 / 118 | NO DIFFERENCES FOUND |

Verification results:

- 13 of 13 unit tests passed.
- Five pipeline integration checks passed.
- Both local Git testing hooks passed all 13 tests.
- 397,567 Dockerfiles processed.
- 1,206,009 Hadolint CSV data rows generated.
- Final executable tested with actual Gemma inference,
  all three prompting strategies, YAML generation,
  document comparison, Hadolint execution, and CSV generation.
- Final binary integration test passed without runtime errors.

The executable was built and tested on Apple Silicon macOS.
To rebuild it on a supported target platform after installing
the required dependencies, run:

    python -m PyInstaller --noconfirm --clean comp5700-project.spec

The full CIS-derived Task 1 and Task 2 outputs are retained
locally rather than publicly distributed. They can be regenerated
using the supplied program and authorized benchmark inputs.
