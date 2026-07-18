# Documentation

Use this reading order when joining the project:

1. [Getting started](getting-started.md) — install Python packages and browsers, activate the environment, and confirm the starter suite works.
2. [Writing tests](writing-tests.md) — learn project conventions before adding or reviewing tests.
3. [Reports and screenshots](reporting.md) — understand the evidence produced by a failure.
4. [Architecture](architecture.md) — understand the framework only after using it as a test author.
5. [CI and maintenance](ci-and-maintenance.md) — operate the suite as part of a team.
6. [Troubleshooting](troubleshooting.md) — diagnose common local and CI problems.

## Role-based shortcuts

| Role | Start with |
| --- | --- |
| New test author | Getting started, then Writing tests |
| Test reviewer | Writing tests review checklist, then Reports and screenshots |
| Framework maintainer | Architecture, then CI and maintenance |
| CI owner | CI and maintenance, then Troubleshooting |
| Developer investigating a failure | Reports and screenshots, then Troubleshooting |

## Glossary

| Term | Meaning in this project |
| --- | --- |
| Browser | Chromium, Firefox, or WebKit, controlled by Playwright. |
| Browser context | An isolated browser session with its own cookies and local storage. |
| Fixture | A pytest-provided dependency requested as a test-function argument, such as `page` or `step`. |
| Headless | Browser execution without a visible window; this is the default and how CI runs. |
| Headed | Browser execution with a visible window, enabled with `--headed`. |
| Hook | A pytest or pytest-html extension function called at a defined lifecycle point. |
| Locator | Playwright's description of how to find an element. |
| Named step | A `with step("description"):` block that captures a screenshot if it fails. |
| Page | A Playwright browser tab supplied by the `page` fixture. |
| Run ID | Local timestamp used to group screenshots from one pytest session. |
| Test item | pytest's internal object representing one collected test execution. |
| Trace | A Playwright diagnostic artifact containing actions, DOM snapshots, timing, and network details. |

## Documentation maintenance rule

Update the relevant guide in the same change whenever you alter:

- setup commands;
- supported Python or dependency versions;
- fixture names or behavior;
- report fields or output paths;
- browser configuration;
- environment variables;
- CI steps or artifact names; or
- troubleshooting procedures.

