from __future__ import annotations

import base64
import html
import os
import re
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterator

import pytest
import pytest_html
from playwright.sync_api import Page
from pytest_metadata.plugin import metadata_key


PROJECT_ROOT = Path(__file__).parent.resolve()
REPORT_DIR = PROJECT_ROOT / "reports"
SCREENSHOTS_ROOT = PROJECT_ROOT / "screenshots"
RUN_STARTED_AT = datetime.now().astimezone()
RUN_STARTED_MONOTONIC = time.monotonic()
RUN_ID = RUN_STARTED_AT.strftime("%Y-%m-%d_%H-%M-%S")
RUN_SCREENSHOT_DIR = SCREENSHOTS_ROOT / RUN_ID


@dataclass(frozen=True)
class FailureScreenshot:
    step_name: str
    path: Path


def _safe_filename(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._")
    return cleaned[:120] or "failure"


def _capture_screenshot(item: pytest.Item, page: Page, step_name: str) -> None:
    """Save a full-page screenshot and remember it for the HTML report."""
    RUN_SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().astimezone().strftime("%H-%M-%S-%f")
    test_id = _safe_filename(item.nodeid)[:80]
    step_id = _safe_filename(step_name)[:40]
    filename = f"{test_id}-{step_id}-{timestamp}.png"
    screenshot_path = RUN_SCREENSHOT_DIR / filename

    try:
        page.screenshot(path=str(screenshot_path), full_page=True)
    except Exception as exc:  # A closed or crashed page must not hide the real failure.
        capture_errors = getattr(item, "_screenshot_capture_errors", [])
        capture_errors.append(f"{step_name}: {exc}")
        item._screenshot_capture_errors = capture_errors
        return

    screenshots = getattr(item, "_failure_screenshots", [])
    screenshots.append(FailureScreenshot(step_name=step_name, path=screenshot_path))
    item._failure_screenshots = screenshots


class StepRunner:
    """Context manager factory that screenshots any failed named test step."""

    def __init__(self, request: pytest.FixtureRequest, page: Page) -> None:
        self._item = request.node
        self._page = page

    @contextmanager
    def __call__(self, name: str) -> Iterator[None]:
        try:
            yield
        except Exception:
            _capture_screenshot(self._item, self._page, name)
            raise


@pytest.fixture
def step(request: pytest.FixtureRequest, page: Page) -> StepRunner:
    """Use ``with step('description')`` around each logical test step."""
    return StepRunner(request, page)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    return {
        **browser_context_args,
        "viewport": {"width": 1440, "height": 900},
    }


def pytest_configure(config: pytest.Config) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOTS_ROOT.mkdir(parents=True, exist_ok=True)

    try:
        requested_browsers = config.getoption("browser")
    except ValueError:
        requested_browsers = ["chromium"]

    if isinstance(requested_browsers, str):
        requested_browsers = [requested_browsers]

    metadata = config.stash[metadata_key]
    metadata["Browser(s)"] = ", ".join(requested_browsers or ["chromium"])
    metadata["Execution started"] = RUN_STARTED_AT.isoformat(timespec="seconds")
    metadata["Screenshot archive"] = str(Path("screenshots") / RUN_ID)


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    metadata = session.config.stash[metadata_key]
    metadata["Execution finished"] = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
    metadata["Total duration"] = f"{time.monotonic() - RUN_STARTED_MONOTONIC:.3f} seconds"


def pytest_runtest_setup(item: pytest.Item) -> None:
    item._test_started_at = datetime.now().astimezone()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()
    report.browser = item.funcargs.get("browser_name", "n/a")
    started_at = getattr(item, "_test_started_at", RUN_STARTED_AT)
    report.started_at = started_at.isoformat(timespec="seconds")

    if report.when != "call" or not report.failed:
        return

    screenshots = getattr(item, "_failure_screenshots", [])
    if not screenshots:
        page = item.funcargs.get("page")
        if page is not None:
            _capture_screenshot(item, page, "unhandled-test-failure")
            screenshots = getattr(item, "_failure_screenshots", [])

    extras = getattr(report, "extras", [])
    for screenshot in screenshots:
        image_bytes = screenshot.path.read_bytes()
        embedded_png = base64.b64encode(image_bytes).decode("ascii")
        relative_path = os.path.relpath(screenshot.path, REPORT_DIR).replace(os.sep, "/")
        label = html.escape(screenshot.step_name)
        extras.append(
            pytest_html.extras.html(
                f'<div class="failure-screenshot">'
                f'<p><strong>Failed step:</strong> {label}</p>'
                f'<a href="{relative_path}" target="_blank">'
                f'<img src="data:image/png;base64,{embedded_png}" '
                f'alt="Screenshot for {label}" '
                f'style="max-width: 900px; width: 100%; border: 1px solid #bbb;" />'
                f'</a></div>'
            )
        )

    for error in getattr(item, "_screenshot_capture_errors", []):
        extras.append(
            pytest_html.extras.text(error, name="Screenshot capture error")
        )
    report.extras = extras


def pytest_html_report_title(report) -> None:
    report.title = "Playwright website test report"


def pytest_html_results_table_header(cells: list[str]) -> None:
    cells.insert(2, '<th class="sortable">Browser</th>')
    cells.insert(3, '<th class="sortable time" data-column-type="time">Started</th>')


def pytest_html_results_table_row(report, cells: list[str]) -> None:
    cells.insert(2, f"<td>{html.escape(report.browser)}</td>")
    cells.insert(3, f'<td class="col-time">{html.escape(report.started_at)}</td>')


def pytest_html_duration_format(duration: float) -> str:
    return f"{duration:.3f} s"
