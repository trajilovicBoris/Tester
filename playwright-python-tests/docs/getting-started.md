# Getting started

This guide explains the installation process in detail. If the project already runs on your machine, continue with [Writing tests](writing-tests.md).

## 1. Install Python

Use Python 3.10 or newer. Check the active version:

```bash
python --version
```

On macOS or Linux, the command may be `python3 --version`. On Windows, the Python launcher also supports `py --version`.

If multiple Python versions are installed, use the same command consistently when creating the virtual environment. For example:

```bash
python3.12 -m venv .venv
```

## 2. Open a terminal in the project directory

The project directory is the folder containing `pyproject.toml` and `conftest.py`.

Check your current location:

macOS or Linux:

```bash
pwd
ls
```

Windows PowerShell:

```powershell
Get-Location
Get-ChildItem
```

If `pyproject.toml` is not listed, change into the extracted project directory first:

```bash
cd playwright-python-tests
```

## 3. Create a virtual environment

A virtual environment isolates this project's packages from other Python projects on your computer.

Windows:

```powershell
py -m venv .venv
```

macOS or Linux:

```bash
python3 -m venv .venv
```

The new `.venv` directory is intentionally ignored by Git.

## 4. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
.venv\Scripts\activate.bat
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Most terminals show `(.venv)` at the beginning of the prompt after activation. Confirm that the environment's interpreter is active:

macOS or Linux:

```bash
which python
```

Windows PowerShell:

```powershell
Get-Command python
```

The displayed path should be inside this project's `.venv` directory.

You must activate the environment again when opening a new terminal. Leave it with:

```bash
deactivate
```

## 5. Install Python dependencies

Upgrade the package installer, then install the project:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

The trailing dot means "install the project in the current directory." Editable mode (`-e`) means code and test changes are available immediately without reinstalling the project.

The dependencies are declared in `pyproject.toml`:

- `pytest` discovers and runs tests;
- `playwright` controls browsers;
- `pytest-playwright` supplies pytest browser fixtures and CLI options;
- `pytest-html` creates the HTML report; and
- `pytest-metadata` supplies the report's environment section.

Verify the test runner:

```bash
pytest --version
```

## 6. Install a browser

Python packages do not include the browser binary. Install Chromium separately:

```bash
python -m playwright install chromium
```

On a fresh Linux CI machine or container, system libraries may also be needed:

```bash
python -m playwright install --with-deps chromium
```

Install all supported browsers when cross-browser testing is required:

```bash
python -m playwright install chromium firefox webkit
```

Browser downloads can be large. They are normally needed only after the first setup or after a Playwright upgrade requires a newer browser revision.

## 7. Confirm test discovery

List tests without opening a browser:

```bash
pytest --collect-only -q
```

You should see the example test and the failure demonstration. The browser name may appear as `[chromium]` because pytest-playwright parameterizes browser tests.

## 8. Run the starter suite

```bash
pytest
```

Expected result:

- `tests/test_example.py` passes;
- `tests/test_failure_demo.py` is skipped unless `RUN_FAILURE_DEMO=1`; and
- `reports/report.html` is created.

If the example website cannot be reached, check your internet connection, proxy, VPN, and firewall settings.

## 9. Configure VS Code

VS Code is optional. If you use it:

1. Install the Microsoft Python extension.
2. Open the project folder, not only an individual Python file.
3. Open the Command Palette.
4. Select **Python: Select Interpreter**.
5. Choose the interpreter inside `.venv`.
6. Select **Testing** in the side bar and configure pytest if prompted.

If test discovery does not refresh, run **Python: Configure Tests**, choose pytest, and select the `tests` directory.

## 10. Create a clean local baseline

Before changing code, run:

```bash
pytest
```

This establishes whether the starter project works on your machine. When a later change fails, you can distinguish a new test problem from an installation problem.

## Operating-system notes

### PowerShell script execution is disabled

If PowerShell refuses to activate `.venv`, use Command Prompt with `.venv\Scripts\activate.bat`, or review the execution-policy option in [Troubleshooting](troubleshooting.md).

### Linux reports missing shared libraries

Run:

```bash
python -m playwright install --with-deps chromium
```

This may require administrator privileges because system packages are installed.

### Apple Silicon

Use a native ARM64 Python installation where possible. Avoid mixing an Intel Python interpreter with ARM-native packages and terminals.

## Next step

Continue with [Writing tests](writing-tests.md), then intentionally run the included failure demonstration to become familiar with the report before debugging a real failure.

