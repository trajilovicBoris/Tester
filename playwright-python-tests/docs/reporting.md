# Reports and screenshots

The reporting layer is designed to answer four questions quickly:

1. What failed?
2. Which logical step failed?
3. What did the page look like at that moment?
4. Which browser and execution timing were involved?

## Output locations

Every normal run creates or updates:

```text
reports/report.html
```

Every run also reserves a timestamped screenshot directory:

```text
screenshots/2026-07-18_21-30-45/
```

The actual timestamp uses the machine's local timezone. Screenshot files are created only when capture is needed.

## Report contents

The Environment section includes:

- Python version;
- platform;
- pytest and plugin versions;
- requested browser or browsers;
- execution start time;
- execution finish time;
- total run duration; and
- the screenshot archive path for that run.

The Results table includes:

- result status;
- test identifier;
- browser;
- test start time;
- test duration; and
- expandable log and screenshot details.

Passed rows are collapsed by default to make failures easier to spot.

## Named-step failure

Given this test:

```python
def test_profile(page, step) -> None:
    with step("open profile"):
        page.goto("https://your-site.example/profile")

    with step("verify user name"):
        expect(page.get_by_test_id("user-name")).to_have_text("Test User")
```

If the second step fails, the framework takes the screenshot while the browser page still exists. The report labels it `verify user name`.

The PNG filename contains:

- a sanitized test identifier;
- a sanitized step name; and
- a high-resolution local timestamp.

Example:

```text
tests_test_profile.py_test_profile-verify_user_name-21-30-48-123456.png
```

Unsafe filename characters are replaced so the archive works on Windows, macOS, and Linux.

## Failure outside a named step

If a test using the `page` fixture fails outside `with step(...)`, the pytest report hook attempts a fallback screenshot named:

```text
unhandled-test-failure
```

This protects older tests that have not yet been converted to named steps. New tests should still use named steps because the label gives much better diagnostic context.

## Screenshot capture failure

Screenshot capture can fail if:

- the page was closed before the exception;
- the browser crashed;
- the operating system cannot write to the output directory; or
- Playwright is no longer connected to the browser.

The framework deliberately preserves the original test failure. A screenshot-capture error is added to the report as extra information instead of replacing the real failure.

## Embedded preview and archived original

Each captured PNG serves two purposes:

- its bytes are embedded as a base64 preview in `report.html`; and
- the original file remains in the timestamped `screenshots` directory.

The embedded preview makes the HTML report portable. The link around the preview points to the archived PNG, which is useful for full-size inspection and long-term storage.

When sharing only the HTML file, the preview remains visible. The link to the original works only when the corresponding `screenshots` directory is shared with the same relative layout.

## Report overwrite behavior

The default report file is overwritten by the next `pytest` run:

```text
reports/report.html
```

Archived screenshots are not automatically deleted. To keep several named reports, override the report path:

```bash
pytest --html=reports/checkout-chromium.html --self-contained-html
```

For a unique shell-generated filename, use your operating system's preferred scripting approach. CI normally avoids this problem by uploading each workflow run as a separate artifact.

## Screenshot retention

The project intentionally keeps screenshot folders for future lookup. Decide and document a retention policy for your team, for example:

- local developer machines: delete artifacts older than 14 days;
- pull requests: keep CI artifacts for 30 days; and
- release validation: keep artifacts for the release's support period.

The `reports/`, `screenshots/`, and `test-results/` paths are ignored by Git. Do not commit generated reports or screenshots unless the team has a specific, reviewed reason.

Before sharing screenshots, check them for:

- passwords or tokens displayed in the UI;
- email addresses and other personal data;
- confidential customer information; and
- internal URLs or identifiers.

## Browser information

When a real pytest-playwright browser fixture is active, each result row shows `chromium`, `firefox`, or `webkit`.

A multi-browser run creates a separate test result for each browser:

```bash
pytest --browser chromium --browser firefox --browser webkit
```

The report's Environment section lists all requested browsers. Each row shows the browser for that specific test execution.

## Duration information

The standard pytest-html duration is formatted to three decimal places:

```text
1.237 s
```

The Environment section also contains total run duration. Individual durations help find slow tests; total duration helps track overall suite growth.

Do not treat a single local run as a performance benchmark. Browser startup, network latency, machine load, and caching all affect execution time.

## Customizing the report

### Change the title

Edit `pytest_html_report_title` in `conftest.py`:

```python
def pytest_html_report_title(report) -> None:
    report.title = "Customer portal regression report"
```

### Change the output path

Edit `addopts` in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
addopts = "--html=reports/regression.html --self-contained-html"
```

### Capture only the viewport

Change the screenshot call in `_capture_screenshot`:

```python
page.screenshot(path=str(screenshot_path), full_page=False)
```

Full-page screenshots provide more page context but can become tall and large. Viewport screenshots more closely show what the user saw when the failure occurred.

### Change screenshot location

Update `SCREENSHOTS_ROOT` in `conftest.py`. Keep the report's relative-link behavior in mind if the new location is outside the project.

## Reading a failed result

Use this order:

1. Read the test identifier and failed step name.
2. Read the final exception and traceback.
3. Inspect the embedded screenshot.
4. Open the archived PNG when full resolution is needed.
5. Confirm the browser and timestamps.
6. Re-run the single test locally in headed mode.

Example:

```bash
pytest tests/test_checkout.py::test_card_payment --headed --slowmo 300 -v
```

Avoid immediately adding a fixed delay. First determine whether the problem is a locator, assertion, data, application, environment, or genuine timing issue.

## Optional Playwright artifacts

The pytest-playwright plugin can also collect traces and videos:

```bash
pytest --tracing retain-on-failure --video retain-on-failure
```

These artifacts normally appear below `test-results/`. They complement screenshots:

- screenshots show the final visual state;
- traces show actions, DOM snapshots, network activity, and timing; and
- videos show the visible sequence.

Traces and videos consume more disk space. Enable them selectively or define a team retention policy.

