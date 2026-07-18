# Writing tests

This guide covers the conventions that keep browser tests readable, reliable, and easy to debug.

## Test discovery rules

By default, pytest searches the `tests` directory configured in `pyproject.toml`.

Use these naming conventions:

- filenames: `test_<feature>.py`;
- functions: `test_<expected_behavior>`; and
- classes, when needed: `Test<Feature>`.

Good examples:

```text
tests/test_login.py
tests/test_checkout.py
tests/test_password_reset.py
```

## Anatomy of a test

Use Arrange, Act, Assert as a mental model:

```python
from playwright.sync_api import Page, expect


def test_search_finds_a_product(page: Page, step) -> None:
    with step("open product search"):
        page.goto("https://your-site.example/products")

    with step("search for a keyboard"):
        page.get_by_label("Search products").fill("keyboard")
        page.get_by_role("button", name="Search").click()

    with step("verify matching results"):
        expect(page.get_by_role("heading", name="Search results")).to_be_visible()
        expect(page.get_by_text("Mechanical Keyboard")).to_be_visible()
```

The test name explains the user-visible behavior. Step names explain where the test is in the journey. Assertions prove the expected outcome.

## Named steps

Wrap every meaningful action or group of closely related actions in `with step("..."):`.

Good step names describe an observable action or result:

```python
with step("submit valid credentials"):
    ...

with step("verify the account menu is displayed"):
    ...
```

Avoid vague names:

```python
with step("step 1"):
    ...

with step("do click"):
    ...
```

Keep steps focused. A 30-line step makes the screenshot less informative because many actions could have caused the final state.

When any Python or Playwright exception leaves the step:

1. the framework tries to capture a full-page screenshot;
2. it records the screenshot for the HTML report; and
3. it re-raises the original exception.

Because the exception is re-raised, the test normally stops at its first failed step. This preserves pytest's standard failure behavior.

## Choosing stable locators

Prefer locators that reflect how a user or assistive technology identifies an element.

Recommended order:

1. `get_by_role(...)` for buttons, headings, links, and other semantic elements;
2. `get_by_label(...)` for form fields;
3. `get_by_placeholder(...)` when no label is available;
4. `get_by_text(...)` for stable visible text;
5. `get_by_test_id(...)` for an explicit testing contract; and
6. CSS or XPath only when a user-facing locator is not practical.

Examples:

```python
page.get_by_role("button", name="Save")
page.get_by_label("Email address")
page.get_by_test_id("order-total")
```

Avoid selectors tied to visual implementation details:

```python
page.locator("div:nth-child(4) > span.btn-primary")
```

Such selectors often break when layout or styling changes even though the user experience still works.

If several elements match, narrow the locator intentionally:

```python
product = page.get_by_role("listitem").filter(has_text="Mechanical Keyboard")
product.get_by_role("button", name="Add to cart").click()
```

## Assertions and automatic waiting

Use Playwright's `expect` assertions:

```python
expect(page.get_by_text("Saved successfully")).to_be_visible()
expect(page).to_have_url("https://your-site.example/dashboard")
expect(page.get_by_test_id("cart-count")).to_have_text("1")
```

Playwright assertions retry until the expected condition is met or the timeout expires. This is more reliable than immediate Python assertions for changing browser state.

Avoid fixed sleeps:

```python
# Avoid this.
page.wait_for_timeout(5_000)
```

Wait for a meaningful condition instead:

```python
expect(page.get_by_text("Payment accepted")).to_be_visible()
```

Use normal Python assertions for values already returned to Python and not expected to change:

```python
response = page.request.get("https://your-site.example/api/health")
assert response.status == 200
```

## Navigation

Use complete URLs in simple tests:

```python
page.goto("https://your-site.example/login")
```

For environments such as development, staging, and production, pass a base URL on the command line and use the `base_url` fixture:

```python
def test_homepage(page: Page, base_url: str, step) -> None:
    with step("open homepage"):
        page.goto(base_url)
```

Run it with:

```bash
pytest --base-url https://staging.your-site.example
```

Do not run destructive tests against production unless the team has explicitly designed and approved them for that environment.

## Test data and credentials

Never commit passwords, API keys, session cookies, or real customer data.

Read non-secret configuration from environment variables:

```python
import os

import pytest


@pytest.fixture
def test_user_email() -> str:
    value = os.getenv("TEST_USER_EMAIL")
    if not value:
        pytest.skip("TEST_USER_EMAIL is not configured")
    return value
```

Secrets can appear in failure output and screenshots. Use dedicated test accounts with limited permissions and non-sensitive data.

## Test independence

Each test should be able to run alone and in any order.

Prefer:

- creating the data needed by the test;
- unique data values such as a timestamp or generated identifier;
- cleanup through fixtures or APIs; and
- one isolated user journey per test.

Avoid:

- depending on another test having run first;
- sharing mutable global data;
- reusing one account when parallel tests modify it; and
- requiring a specific test order.

Playwright gives each test a fresh browser context, so cookies and local storage do not automatically carry between tests.

## Page objects for a growing suite

When several tests repeat the same page interactions, introduce a small page object. Keep assertions in tests unless the assertion is part of a reusable business action.

Example `pages/login_page.py`:

```python
from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self, base_url: str) -> None:
        self.page.goto(f"{base_url}/login")

    def log_in(self, email: str, password: str) -> None:
        self.page.get_by_label("Email").fill(email)
        self.page.get_by_label("Password").fill(password)
        self.page.get_by_role("button", name="Sign in").click()
```

Example test:

```python
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


def test_valid_login(page: Page, base_url: str, step) -> None:
    login = LoginPage(page)

    with step("open login page"):
        login.open(base_url)

    with step("sign in"):
        login.log_in("tester@example.com", "test-password")

    with step("verify dashboard"):
        expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()
```

Do not create page objects for one-line actions or mirror every HTML element as a class property. Abstractions should reduce duplication and clarify business intent.

## Parameterized tests

Use pytest parameterization when the same behavior should be checked with several inputs:

```python
import pytest
from playwright.sync_api import Page, expect


@pytest.mark.parametrize(
    ("search_term", "expected_result"),
    [
        ("keyboard", "Mechanical Keyboard"),
        ("mouse", "Wireless Mouse"),
    ],
)
def test_product_search(
    page: Page,
    step,
    search_term: str,
    expected_result: str,
) -> None:
    with step(f"search for {search_term}"):
        page.goto("https://your-site.example/products")
        page.get_by_label("Search products").fill(search_term)
        page.get_by_role("button", name="Search").click()

    with step(f"verify {expected_result} is returned"):
        expect(page.get_by_text(expected_result)).to_be_visible()
```

Each parameter combination appears as a separate report result.

## Skipping and marking tests

Skip a test only when the reason is understood:

```python
import pytest


@pytest.mark.skip(reason="Feature is not deployed to this environment")
def test_new_feature(page, step) -> None:
    ...
```

The included failure demonstration uses `skipif` so it runs only when explicitly enabled.

Register custom markers in `pyproject.toml` before using them broadly. This avoids spelling mistakes and pytest warnings.

## Debugging a test

Run the browser visibly and slow down interactions:

```bash
pytest tests/test_login.py --headed --slowmo 500 -v
```

Run only one test:

```bash
pytest tests/test_login.py::test_user_can_log_in --headed
```

Use Playwright's inspector:

macOS or Linux:

```bash
PWDEBUG=1 pytest tests/test_login.py -s
```

Windows PowerShell:

```powershell
$env:PWDEBUG = "1"
pytest tests/test_login.py -s
```

For a normal failure, inspect the traceback, failed step name, embedded screenshot, and archived PNG before adding waits or changing selectors.

## Review checklist

Before submitting a new test, confirm:

- the filename and function follow test-discovery conventions;
- the test name describes behavior;
- steps have useful names and focused scope;
- locators are user-facing and stable;
- Playwright assertions are used for changing browser state;
- there are no fixed sleeps without a documented reason;
- the test runs independently;
- secrets and real personal data are absent;
- the test passes headlessly; and
- a deliberate local failure produces a useful screenshot.

