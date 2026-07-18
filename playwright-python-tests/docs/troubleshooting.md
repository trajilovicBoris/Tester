# Troubleshooting

Use the exact error message to find the relevant section. Run commands from the directory containing `pyproject.toml` unless stated otherwise.

## `python`, `python3`, or `py` is not found

Python is not installed or is not on the shell's `PATH`.

- Windows commonly uses `py`.
- macOS and Linux commonly use `python3`.
- Restart the terminal after installing Python.

Confirm Python 3.10 or newer before creating `.venv`.

## `pytest` is not found

The virtual environment is not active or dependencies were not installed.

Activate it, then run:

```bash
python -m pip install -e .
python -m pytest --version
```

Using `python -m pytest` can help confirm which Python interpreter is running pytest.

## PowerShell refuses to run `Activate.ps1`

PowerShell execution policy may block local scripts. A temporary process-only option is:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

This setting applies only to the current PowerShell process. Follow your organization's security policy. Alternatively, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

## `Executable doesn't exist` or browser not installed

Install the selected browser with the active virtual environment:

```bash
python -m playwright install chromium
```

For Firefox or WebKit:

```bash
python -m playwright install firefox webkit
```

After upgrading Playwright, run the install command again because the required browser revision may have changed.

## Linux browser has missing dependencies

Install Playwright's system dependencies and browser:

```bash
python -m playwright install --with-deps chromium
```

This may require elevated permissions. In locked-down environments, ask the image or system administrator to add the supported libraries.

## Browser download fails behind a proxy or firewall

Confirm that your proxy or VPN allows Playwright's browser download endpoints. Use organization-approved proxy environment variables and certificate configuration.

Do not disable TLS verification as a general workaround. Ask your network administrator for the correct trusted-certificate configuration.

If CI succeeds but a workstation fails, compare proxy, VPN, DNS, and endpoint-security settings.

## No tests are collected

Check all of the following:

- the file is under `tests/`;
- its name starts with `test_`;
- the function name starts with `test_`;
- it is not inside a class whose name fails pytest's conventions; and
- Python can import the file without a syntax or import error.

Inspect collection:

```bash
pytest --collect-only -q
```

## The example test cannot reach `example.com`

The included example needs public internet access. Check:

- network connection;
- VPN;
- proxy;
- firewall;
- DNS; and
- whether the environment intentionally blocks public sites.

Replace the example URL with an accessible test environment when using this project inside a restricted network.

## A locator matches more than one element

Playwright strict mode requires actions to target one element. Make the locator more specific using an accessible name, container, filter, or test ID.

Example:

```python
row = page.get_by_role("row").filter(has_text="Order 123")
row.get_by_role("button", name="Open").click()
```

Do not immediately switch to `nth(0)` unless the position is genuinely part of the requirement. Positional selectors can hide duplicate-element defects.

## A test times out

First identify which operation timed out from the traceback.

Common causes:

- incorrect URL;
- element locator no longer matches;
- application did not reach the expected state;
- test data is missing;
- an overlay blocks the action;
- authentication expired; or
- the environment is unavailable.

Re-run one test visibly:

```bash
pytest path/to/test_file.py::test_name --headed --slowmo 500 -v
```

Inspect the report screenshot. Prefer waiting for a meaningful state over increasing every timeout.

## A test is flaky

A flaky test sometimes passes and sometimes fails without a relevant code change.

Investigate:

- unstable selectors;
- shared or stale data;
- test-order dependency;
- animations or overlays;
- asynchronous application state not covered by an assertion;
- network service instability; and
- parallel tests modifying the same account.

Do not hide flakiness with retries before understanding the cause. Retries can be useful for measurement, but they do not repair an unreliable test.

## No screenshot appears for a failure

Check whether:

- the test requests `page` or `step`;
- the failure occurred in the call phase rather than fixture setup;
- the page was manually closed;
- the browser crashed;
- `screenshots/` is writable; and
- the report contains a `Screenshot capture error` extra.

New tests should place meaningful actions and assertions inside `with step(...)`.

Setup failures may happen before a page exists, and teardown failures may happen after it is closed. Automatic screenshots are not guaranteed for those phases.

## Screenshot exists but its original-file link does not work

The thumbnail is embedded, but the link uses a relative path to the archived PNG.

Keep this layout when moving or sharing artifacts:

```text
reports/report.html
screenshots/<run-id>/<file>.png
```

If only the HTML report is shared, the preview remains visible but the link to the separate original cannot resolve.

## Report shows the wrong browser or `n/a`

Normal tests using pytest-playwright's `page` fixture should show the active browser.

`n/a` can appear when:

- a test does not use Playwright browser fixtures;
- a custom `page` fixture replaces pytest-playwright's fixture; or
- the test fails before browser fixture values are available.

Confirm that the test uses the standard `page: Page` fixture and run with an explicit browser:

```bash
pytest --browser chromium
```

## Report file is missing

Confirm the pytest configuration is loaded:

```bash
pytest --trace-config
```

Run with explicit report flags:

```bash
pytest --html=reports/report.html --self-contained-html
```

Check directory permissions and confirm the command is running from this project, so pytest finds `pyproject.toml`.

## Report is unexpectedly large

Full-page PNGs are embedded into the HTML as base64 data. Several large screenshots can produce a large report.

Options:

- capture only the viewport by setting `full_page=False`;
- reduce the configured viewport;
- keep fewer failure screenshots; or
- use external images instead of embedding, accepting that the report will no longer be self-contained.

## HTTPS certificate errors in a test environment

Fix the environment's certificate chain when possible. If the team explicitly accepts invalid certificates in a non-production test environment, extend `browser_context_args`:

```python
return {
    **browser_context_args,
    "viewport": {"width": 1440, "height": 900},
    "ignore_https_errors": True,
}
```

Do not apply this silently to release or production validation.

## CI passes locally but fails remotely

Compare:

- Python and dependency versions;
- browser engine;
- headless versus headed mode;
- environment URL;
- secrets and test accounts;
- timezone and locale;
- network access;
- available fonts;
- viewport; and
- test data.

Download the CI report and screenshots before rerunning. The failure state may disappear after data or deployment changes.

## CI fails to upload artifacts

Verify:

- the upload step has `if: always()`;
- paths match `reports/report.html` and `screenshots/`;
- the test command did not terminate the entire runner; and
- the workflow has permission and storage quota for artifacts.

The included workflow uses `if-no-files-found: warn` so a missing screenshot folder does not replace the real test result with an upload failure.

## Reset the local environment

If the virtual environment is corrupt, deactivate it, remove only the project's `.venv` directory, then recreate it using the setup guide.

Before deleting anything, confirm your terminal is in the project and the target is exactly `.venv`, not a parent or home directory.

Then repeat:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m playwright install chromium
```

Use the Windows commands from [Getting started](getting-started.md) when applicable.

## Information to include when asking for help

Provide:

- the exact command;
- complete traceback, starting at the first error;
- operating system;
- `python --version`;
- `pytest --version`;
- browser name;
- whether the run was headed or headless;
- environment URL, excluding secrets;
- `reports/report.html`; and
- the matching screenshot directory.

This information normally reduces a back-and-forth support conversation to one useful diagnosis.

