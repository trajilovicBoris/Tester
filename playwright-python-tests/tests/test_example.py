from playwright.sync_api import Page, expect


def test_example_domain(page: Page, step) -> None:
    with step("open the example website"):
        page.goto("https://example.com")

    with step("verify the page heading"):
        expect(page.get_by_role("heading", name="Example Domain")).to_be_visible()

    with step("verify the information link"):
        expect(page.get_by_role("link", name="More information...")).to_be_visible()

