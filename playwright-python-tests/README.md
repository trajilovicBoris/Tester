# Python Playwright website-testing starter

A ready-to-use browser-testing project built with Python, pytest, and Playwright.

When a named test step fails, the framework automatically:

1. takes a full-page screenshot before the browser is closed;
2. saves the PNG in a timestamped screenshot archive;
3. embeds the screenshot in the HTML report; and
4. records the browser, test start time, test duration, and overall run duration.

This README gets a new team member from zero to a first test. More detailed guides are in [`docs/`](docs/).

## What you get

- Chromium is the default browser; Firefox and WebKit are supported.
- Every test receives a fresh, isolated browser context.
- Logical steps are easy to read: `with step("verify dashboard"):`.
- Failed named steps receive their own screenshots.
- Failures outside a named step receive a fallback screenshot.
- The HTML report can be shared as one file because screenshot previews are embedded.
- Original PNG files remain available for future lookup.
- A GitHub Actions workflow runs the suite and uploads the report and screenshots.
- One passing example and one opt-in failure demonstration are included.

## Prerequisites

You need:

- Python 3.10 or newer;
- `pip`, included with normal Python installations;
- internet access during initial package and browser installation; and
- a terminal such as PowerShell, Terminal, Bash, or the VS Code terminal.

Check Python before continuing:

```bash
python --version
```

If `python` is not found on macOS or Linux, try `python3 --version`. On Windows, try `py --version`.

## Five-minute setup

### Windows PowerShell

Open PowerShell in the project directory and run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python -m playwright install chromium
pytest
```

### macOS or Linux

Open a terminal in the project directory and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m playwright install chromium
pytest
```

The first four commands create and activate an isolated Python environment and install the project. The fifth installs the Chromium binary managed by Playwright. The last command runs all tests.

A successful first run should finish with one passing test and one skipped failure demonstration.

## Open the test report

After `pytest` finishes, open:

```text
reports/report.html
```

You can double-click the file in a file explorer or open it from the terminal:

macOS:

```bash
open reports/report.html
```

Linux:

```bash
xdg-open reports/report.html
```

Windows PowerShell:

```powershell
Start-Process reports\report.html
```

The report contains:

- the test result;
- the browser used by each test;
- the test start time;
- the duration of each test;
- the overall execution start, finish, and duration;
- the Python and plugin versions; and
- embedded screenshots for failures.

Original screenshot files are stored separately under:

```text
screenshots/<year-month-day_hour-minute-second>/
```

Each run creates a new timestamped screenshot directory. `reports/report.html` is overwritten by the next run unless you choose another report filename.

## Run the included failure demonstration

The failure demonstration is skipped during normal runs. Enable it when you want to see the screenshot-reporting workflow.

macOS or Linux:

```bash
RUN_FAILURE_DEMO=1 pytest tests/test_failure_demo.py
```

Windows PowerShell:

```powershell
$env:RUN_FAILURE_DEMO = "1"
pytest tests/test_failure_demo.py
```

The command is expected to fail. Open `reports/report.html`, expand the failed result, and click its screenshot. The thumbnail is embedded in the report; the link opens the archived PNG.

Reset the PowerShell variable afterward if necessary:

```powershell
Remove-Item Env:RUN_FAILURE_DEMO
```

## Write your first test

Create `tests/test_login.py`:

```python
from playwright.sync_api import Page, expect


def test_user_can_log_in(page: Page, step) -> None:
    with step("open login page"):
        page.goto("https://your-site.example/login")

    with step("submit valid credentials"):
        page.get_by_label("Email").fill("tester@example.com")
        page.get_by_label("Password").fill("replace-with-test-password")
        page.get_by_role("button", name="Sign in").click()

    with step("verify dashboard is displayed"):
        expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()
```

Run only that file:

```bash
pytest tests/test_login.py
```

Important concepts:

- A test filename must start with `test_` for automatic discovery.
- A test function must also start with `test_`.
- `page` is Playwright's browser-tab fixture.
- `step` is this project's failure-screenshot fixture.
- Put each meaningful action or assertion inside a named step.
- Use Playwright's `expect(...)` assertions because they automatically wait for the expected state.
- A failed step takes a screenshot and re-raises the exception, so normal pytest execution stops that test at its first unhandled failure.

Read [Writing tests](docs/writing-tests.md) before adding a larger test suite.

## Common commands

| Goal | Command |
| --- | --- |
| Run all tests | `pytest` |
| Run one file | `pytest tests/test_example.py` |
| Run one test | `pytest tests/test_example.py::test_example_domain` |
| Show detailed test names | `pytest -v` |
| Show the browser window | `pytest --headed` |
| Slow browser actions by 500 ms | `pytest --headed --slowmo 500` |
| Run Chromium | `pytest --browser chromium` |
| Run Firefox | `pytest --browser firefox` |
| Run WebKit | `pytest --browser webkit` |
| Run all three browsers | `pytest --browser chromium --browser firefox --browser webkit` |
| Stop after the first failure | `pytest -x` |
| Run tests whose names match text | `pytest -k login` |
| List tests without running them | `pytest --collect-only -q` |
| Create a differently named report | `pytest --html=reports/login-report.html --self-contained-html` |

Before using Firefox or WebKit, install their binaries:

```bash
python -m playwright install firefox webkit
```

## Project layout

```text
playwright-python-tests/
├── .github/workflows/tests.yml  # Continuous-integration workflow
├── docs/                        # Detailed team documentation
├── tests/
│   ├── test_example.py          # Passing example
│   └── test_failure_demo.py     # Opt-in screenshot demonstration
├── .gitignore                   # Generated files excluded from Git
├── conftest.py                  # Fixtures, screenshot capture, and report hooks
├── pyproject.toml               # Dependencies and pytest configuration
└── README.md                    # Start here
```

Generated at runtime:

```text
reports/report.html              # Latest HTML report
screenshots/<run-id>/*.png       # Archived failure screenshots
test-results/                    # Playwright artifacts when enabled
```

## How failure reporting works

The `step` fixture is a context manager. If code inside the context raises an exception, it asks Playwright for a full-page PNG, saves the file, and re-raises the original exception. During pytest report creation, the project embeds the captured PNG in the failed result and adds a link to the archived file.

If a test uses `page` but fails outside a named step, the report hook attempts one screenshot called `unhandled-test-failure`. If the page is already closed or has crashed, the original test failure is preserved and the screenshot-capture problem is added to the report instead.

See [Architecture](docs/architecture.md) and [Reports and screenshots](docs/reporting.md) for the complete flow.

## Configuration at a glance

Most project-wide behavior lives in two files:

- `pyproject.toml` controls dependencies, test discovery, the default HTML report path, and report display behavior.
- `conftest.py` controls viewport size, named steps, screenshot storage, metadata, and report columns.

Typical customization points:

| Change | Location |
| --- | --- |
| Default viewport | `browser_context_args` in `conftest.py` |
| Full-page versus viewport screenshot | `_capture_screenshot` in `conftest.py` |
| Report title | `pytest_html_report_title` in `conftest.py` |
| Report output path | `addopts` in `pyproject.toml` |
| Default test directory | `testpaths` in `pyproject.toml` |
| CI Python version | `.github/workflows/tests.yml` |
| CI browser set | `.github/workflows/tests.yml` |

## Documentation map

- [Getting started](docs/getting-started.md) — detailed installation, environment activation, IDE setup, and first-run checks.
- [Writing tests](docs/writing-tests.md) — test structure, locators, assertions, test data, and maintainability patterns.
- [Reports and screenshots](docs/reporting.md) — report contents, failure behavior, artifact paths, retention, and customization.
- [Architecture](docs/architecture.md) — fixtures, hooks, execution flow, and code responsibilities.
- [CI and maintenance](docs/ci-and-maintenance.md) — GitHub Actions, dependency updates, browser updates, and team routines.
- [Troubleshooting](docs/troubleshooting.md) — solutions for installation, browser, timeout, screenshot, and report problems.

## Recommended team workflow

1. Pull the latest code.
2. Activate `.venv`.
3. Install changed dependencies with `python -m pip install -e .`.
4. Run the affected test locally.
5. Run the full suite before opening a pull request.
6. Inspect `reports/report.html` for unexpected skips or failures.
7. Attach the report and relevant archived screenshots to bug reports.
8. Keep credentials and real customer data out of tests, reports, screenshots, and Git.

## Getting help

Start with [Troubleshooting](docs/troubleshooting.md). When asking a teammate for help, include:

- the command you ran;
- the complete terminal error;
- your operating system and Python version;
- the browser name;
- `reports/report.html`; and
- the corresponding folder under `screenshots/`, if one exists.

