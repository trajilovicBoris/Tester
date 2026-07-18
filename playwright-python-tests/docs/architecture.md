# Architecture

This project intentionally keeps its framework layer small. Most behavior is in `conftest.py`, which pytest loads automatically.

## Responsibilities by file

| Path | Responsibility |
| --- | --- |
| `pyproject.toml` | Python requirements, dependencies, pytest defaults, report output path, and test discovery. |
| `conftest.py` | Fixtures, step context manager, screenshot capture, report metadata, report columns, and duration formatting. |
| `tests/test_example.py` | A passing browser-test example. |
| `tests/test_failure_demo.py` | An opt-in failure that demonstrates screenshot reporting. |
| `.github/workflows/tests.yml` | CI setup, Chromium installation, test execution, and artifact upload. |
| `.gitignore` | Excludes virtual environments, caches, generated reports, screenshots, and Playwright artifacts. |
| `docs/` | Onboarding, usage, architecture, reporting, CI, and troubleshooting guidance. |

## Execution flow

```mermaid
flowchart TD
    A["pytest starts"] --> B["Configure report metadata"]
    B --> C["Create browser context and page"]
    C --> D["Run named test step"]
    D -->|Pass| E["Run next step"]
    D -->|Exception| F["Capture archived PNG"]
    F --> G["Re-raise original exception"]
    G --> H["Build failed HTML result"]
    E --> I["Build passed HTML result"]
    H --> J["Finish report and total duration"]
    I --> J
```

## Run-level state

When `conftest.py` is imported, it records:

- `RUN_STARTED_AT`: timezone-aware wall-clock time;
- `RUN_STARTED_MONOTONIC`: monotonic timer used for elapsed duration;
- `RUN_ID`: filesystem-safe run timestamp; and
- `RUN_SCREENSHOT_DIR`: this run's archive directory.

Wall-clock time is useful to people reading reports. A monotonic timer is used for elapsed duration because it is not affected by clock adjustments during the run.

## `FailureScreenshot`

`FailureScreenshot` is a small immutable data object containing:

- `step_name`, displayed in the report; and
- `path`, the archived PNG location.

Instances are stored temporarily on the pytest test item until the result report is built.

## `_safe_filename`

Test identifiers can contain slashes, colons, spaces, brackets, and parameter values. `_safe_filename` replaces unsafe characters, trims leading punctuation, and limits length.

The test identifier and step name are shortened separately before the timestamp is added. This ensures the unique timestamp is not lost when a test has a long parameterized name.

## `_capture_screenshot`

This function owns screenshot creation:

1. create the run directory if necessary;
2. construct a safe, descriptive filename;
3. call `page.screenshot(..., full_page=True)`;
4. record the screenshot on the pytest item; or
5. record a capture error without hiding the test failure.

Keeping capture behavior in one function ensures named-step and fallback screenshots use the same storage and error-handling rules.

## `StepRunner` and the `step` fixture

`StepRunner` is callable so tests can write:

```python
with step("verify dashboard"):
    ...
```

Its context manager performs no work on success. On an exception, it captures a screenshot and re-raises the same exception.

The fixture receives:

- `request`, which exposes the current pytest test item; and
- `page`, the Playwright page that should be captured.

This dependency means requesting `step` also ensures a Playwright page exists.

## Browser context configuration

The session-scoped `browser_context_args` fixture extends pytest-playwright's fixture and sets a default viewport:

```python
{"width": 1440, "height": 900}
```

Each test still receives an isolated browser context. Add shared context options here, such as locale, timezone, HTTPS-error handling, or viewport size.

Be cautious with settings that can hide real defects. For example, ignoring HTTPS errors may be appropriate in a local test environment but inappropriate in release validation.

## Pytest hooks

### `pytest_configure`

Runs near session startup. It:

- creates the report and screenshot root directories;
- reads requested browser names; and
- adds run-start metadata to the pytest-html Environment section.

### `pytest_sessionfinish`

Runs when the test session ends. It adds:

- execution finish time; and
- total elapsed duration.

The hook uses `tryfirst=True` so metadata is added before reporting plugins finalize the document.

### `pytest_runtest_setup`

Records a timezone-aware start time for each test before its setup and call phases.

### `pytest_runtest_makereport`

This is the central result hook. For every phase, it attaches browser and start-time information to the pytest report object.

For a failed call phase, it:

1. checks whether a named step already captured a screenshot;
2. attempts a fallback screenshot when necessary;
3. reads each PNG;
4. embeds the PNG as base64 HTML;
5. links the preview to the archived original; and
6. attaches any screenshot-capture errors.

Setup and teardown failures are not currently given automatic screenshots because a usable `page` fixture may not exist or may already be destroyed.

### pytest-html hooks

The remaining hooks customize presentation:

- `pytest_html_report_title` sets the page title;
- `pytest_html_results_table_header` adds Browser and Started columns;
- `pytest_html_results_table_row` supplies those values; and
- `pytest_html_duration_format` displays seconds with millisecond precision.

## Report portability

The report uses two representations of each screenshot:

- embedded base64 data for a portable thumbnail; and
- a relative path to the original PNG.

This satisfies both easy sharing and long-term artifact lookup. Moving the HTML file alone preserves the preview. Moving the report together with the screenshot tree preserves both preview and original-file link.

## Browser isolation

pytest-playwright's `page` fixture is function-scoped. Each test receives a new browser context and page, preventing cookies, storage, and most state from leaking between tests.

The browser process itself can be reused for efficiency. Tests must still create and clean their application data independently.

## Extension points

As the suite grows, prefer these additions:

- `pages/` for reusable page objects;
- `components/` for reusable UI component objects;
- fixture modules registered as pytest plugins when `conftest.py` becomes large;
- environment configuration fixtures;
- API helpers for fast test-data setup; and
- registered markers for smoke, regression, and feature groups.

Avoid putting all application-specific actions into `conftest.py`. It should remain framework and fixture infrastructure, while page behavior belongs in page or component modules.

## Current design boundaries

- The project uses Playwright's synchronous Python API.
- A test normally stops at its first unhandled failed step.
- The latest report path is overwritten on each run.
- Screenshot directories accumulate until an external cleanup policy removes them.
- Setup and teardown failures do not guarantee screenshots.
- Parallel execution is not configured by default.

These are deliberate starter-project choices. Change them only when the team has a concrete requirement and tests the reporting behavior afterward.

