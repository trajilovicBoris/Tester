import os

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.skipif(
    os.getenv("RUN_FAILURE_DEMO") != "1",
    reason="Set RUN_FAILURE_DEMO=1 to demonstrate screenshot capture.",
)
def test_failure_screenshot_demo(page: Page, step) -> None:
    with step("open the example website"):
        page.goto("https://example.com")

    with step("intentionally fail and capture a screenshot"):
        expect(page.get_by_role("heading", name="This heading does not exist")).to_be_visible(
            timeout=1_000
        )

