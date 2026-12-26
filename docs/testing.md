# Testing the schemas as a contributor

This guide covers internal quality checks for changes to this repository.
For everyday use of the XSDs, follow the [quickstart](quickstart.md).
No Python environment is required to use the published schemas.

The suite covers schema combination, XML validation, errors, documentation
and supported schema versions. See the [schema architecture](versions.md)
and [release checklist](releases.md) before changing version metadata.

## Windows checkout

For a Windows-backed checkout, including access from WSL, use the Windows
root `.venv` and the commands in [AGENTS.md](../AGENTS.md). Replace
`C:\Code\iTop-schema` with the actual Windows root. Run these from PowerShell.

```powershell
cmd.exe /d /s /c "cd /d C:\Code\iTop-schema && powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\tests\prepare-tests.ps1"
cmd.exe /d /s /c "cd /d C:\Code\iTop-schema && powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\tests\run-tests.ps1"
```

Expect Ruff lint and format results, Pyright diagnostics, PSScriptAnalyzer,
Pytest collection and a coverage summary. The portal brick cases are
strict expected failures. A silent exit does not confirm success.
The POSIX examples below apply only to native POSIX checkouts.

## Documentation checks

The pull request suite discovers `tests/test_documentation.py` automatically.
Keep XML fences complete. For copied cases put a relative link labeled
`Test case` immediately before the fence and keep its contents in sync.
The known portal rejection and custom wrapper are checked separately.
When changing public exports or CLI arguments, update [tools.md](tools.md)
and run the full suite. Check both versions after editing shared examples.

The quality checks use Ruff for Python linting and formatting, Pyright for
static type checking, and PSScriptAnalyzer for PowerShell analysis.

## Prerequisites

- Python 3.14
- A Python installation with virtual environment support

## Prepare the test environment

Create a virtual environment and install the project with its test dependencies:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements-dev.txt
```

Direct project dependencies are pinned for reproducible setup in
`scripts/constraints.txt`. Dependabot checks for updates.

On Windows without WSL, use `.venv/Scripts/python.exe` instead of
`.venv/bin/python`.

## Run the tests

Run Pytest with coverage on a native POSIX checkout:

```bash
.venv/bin/python -m pytest \
  --cov=itop_schema \
  --cov-report=term-missing
```

Pytest configuration, test discovery, and coverage source paths are defined in
`pyproject.toml`. The same file enforces the project-wide minimum coverage of
95 percent.

## Run the quality checks

Run Python linting, formatting validation, and static type checking directly:

```bash
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m pyright
```

The PowerShell lifecycle described below runs these checks and Pytest together.

## PowerShell test lifecycle

The scripts below show the individual lifecycle operations. On a
Windows-backed checkout use the command wrapper above for each script.

```powershell
./scripts/tests/prepare-tests.ps1
./scripts/tests/run-tests.ps1
./scripts/tests/cleanup-tests.ps1
```

Reuse a working Python 3.14 environment. Only recreate it if a clean
rebuild is necessary. This deletes the existing `.venv`. First ensure
that VS Code and other processes have released its interpreter.

```powershell
./scripts/tests/prepare-tests.ps1 -Recreate
```

Preparation installs the project's pinned PSScriptAnalyzer version for the
current user when it is missing. PowerShell tool versions are maintained in
`scripts/tool-versions.psd1`.
Use `-SkipPowerShellAnalyzer` when only the Python environment is required.

For a focused check without the full-suite coverage threshold, pass
additional arguments to Pytest. Run the full suite for acceptance.

```powershell
./scripts/tests/run-tests.ps1 -AdditionalPytestArguments @("-k", "validation", "--no-cov")
```

Preview cleanup without removing anything:

```powershell
./scripts/tests/cleanup-tests.ps1 -WhatIf
```

The cleanup script retains `.venv` by default. Remove it explicitly when
needed:

```powershell
./scripts/tests/cleanup-tests.ps1 -IncludeVirtualEnvironment
```

## VS Code Test Explorer

The workspace enables Pytest discovery in `.vscode/settings.json`. After
preparing the environment:

1. Select the Python interpreter from `.venv`.
2. Open the Testing view in VS Code.
3. Discover, run, or debug the tests individually or as a suite.

The recommended Microsoft Python extension is declared in
`.vscode/extensions.json`.

## Versioned schema use cases

Focused integration fixtures below `tests/use_cases/<version>/` validate the
actual modular `<version>/itop_design.xsd` entry points:

- `valid/` contains data model constructs the schema must accept.
- `invalid/` contains constructs the schema must reject.
- `known_limitations/` contains valid iTop constructs represented as strict
  `xfail` tests until the schema supports them.

Run only these contracts through the PowerShell lifecycle. These focused
runs disable coverage and cannot establish the full-suite coverage result.

```powershell
./scripts/tests/run-tests.ps1 tests/test_use_cases_3_2.py -q --no-cov
./scripts/tests/run-tests.ps1 tests/test_use_cases_3_3.py -q --no-cov
```

Use small fixtures that exercise one behavior each. Add larger anonymized real
data models only as complementary end-to-end cases. Never commit original
customer or installation data; derive minimal fixtures with synthetic class,
field, module, query, and label values instead.

## Update generated schemas

`schemas.json` is the canonical list of supported and development schema
versions. After changing a schema input, regenerate every configured file
from the Windows environment:

```powershell
cmd.exe /d /s /c "cd /d C:\Code\iTop-schema && powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\update-dist.ps1"
```

On a native POSIX checkout the CI equivalent is:

```bash
.venv/bin/python scripts/update_dist.py
```

Commit the resulting changes below `dist/` together with their schema inputs.
The manual combine workflow repeats the generation and fails when the committed
distribution files differ.
