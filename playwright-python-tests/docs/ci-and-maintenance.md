# CI and maintenance

The included GitHub Actions workflow runs browser tests automatically on pushes and pull requests.

## Workflow overview

The workflow is stored at:

```text
.github/workflows/tests.yml
```

It performs these actions:

1. checks out the repository;
2. installs Python 3.12;
3. caches downloaded Python packages;
4. installs this project and its dependencies;
5. installs Chromium and required Linux libraries;
6. runs `pytest`; and
7. uploads `report.html` and screenshots even when tests fail.

The final upload step uses `if: always()`. Do not remove it: failure artifacts are most valuable when the test command returns a non-zero exit code.

## Download CI reports

For a GitHub Actions run:

1. open the repository's **Actions** tab;
2. open the relevant workflow run;
3. scroll to **Artifacts**;
4. download `playwright-test-results`; and
5. extract it before opening `reports/report.html`.

Extracting the entire artifact preserves links from report previews to archived PNGs.

## Run the same test locally

The default CI browser is Chromium, matching the local default:

```bash
pytest --browser chromium
```

CI runs headlessly. A test that passes only with `--headed` is not ready for CI. Debug it visibly, then confirm it headlessly before committing.

## Cross-browser CI

To test all browser engines, change the browser-install and test steps:

```yaml
- run: python -m playwright install --with-deps chromium firefox webkit
- run: pytest --browser chromium --browser firefox --browser webkit
```

This increases download size and execution time. A common strategy is:

- Chromium on every pull request; and
- all three engines nightly or before a release.

For larger suites, a workflow matrix can run browsers as separate jobs. This isolates failures and can run browsers concurrently, but creates separate reports and artifacts.

## Environment URLs in CI

Pass the deployment URL explicitly:

```yaml
- run: pytest --base-url "${{ vars.TEST_BASE_URL }}"
```

Tests must request the `base_url` fixture and navigate using it. Store non-sensitive URLs in repository or environment variables.

## Secrets in CI

Store credentials in the CI platform's encrypted secrets, not in source code:

```yaml
- name: Run tests
  env:
    TEST_USER_EMAIL: ${{ secrets.TEST_USER_EMAIL }}
    TEST_USER_PASSWORD: ${{ secrets.TEST_USER_PASSWORD }}
  run: pytest
```

Tests can read them with `os.getenv(...)`.

Remember that browser screenshots may capture secret or personal information displayed by the application. Use dedicated low-privilege test accounts and synthetic data.

Never print credentials to the terminal. Avoid embedding passwords in step names because step names appear in the report and screenshot filenames.

## Dependency updates

Dependencies and accepted version ranges live in `pyproject.toml`.

Recommended update process:

1. create a branch;
2. activate `.venv`;
3. reinstall with upgrade enabled;
4. install the Playwright browser revision required by the new package;
5. run the failure demonstration;
6. run the complete suite; and
7. review the generated HTML report.

Example:

```bash
python -m pip install --upgrade -e .
python -m playwright install chromium
pytest
```

After a Playwright upgrade, always run the browser-install command. Playwright versions are paired with specific browser revisions.

Do not widen dependency ranges or accept major-version upgrades without reading release notes and testing the custom pytest hooks. pytest and pytest-html hook behavior is framework-critical.

## Reproducible installations

The starter uses bounded dependency ranges rather than exact patch pins. This is convenient for a template but can produce different patch versions over time.

For a production team, consider a reviewed lock-file process using the team's chosen dependency tool. Commit the lock file and update it intentionally. Keep `pyproject.toml` as the human-readable source of direct dependency requirements.

## Artifact retention

Generated files are ignored by Git:

```text
reports/
screenshots/
test-results/
```

Define retention in both places:

- local cleanup rules for developer machines; and
- CI artifact-retention settings for workflow runs.

Do not use a cleanup command with an unverified broad path. Confirm the exact report or screenshot directory before deleting old artifacts.

## Adding quality checks

As the project grows, consider adding separate CI steps for:

- formatting;
- linting;
- static type checking;
- test collection; and
- the browser suite.

Keep browser failures distinct from source-quality failures so a new contributor can identify the right fix quickly.

## Pull-request checklist

A browser-test change should normally demonstrate:

- the new or modified test passes locally;
- the full relevant feature path was tested;
- selectors use roles, labels, or test IDs where possible;
- no secret or real personal data was added;
- no unnecessary fixed waits were introduced;
- the test passes headlessly;
- the failure screenshot is useful when an assertion is deliberately changed; and
- CI artifacts are uploaded when the workflow fails.

## Ownership and routine maintenance

Assign clear ownership for:

- dependency upgrades;
- test-account maintenance;
- test-data cleanup;
- flaky-test triage;
- CI artifact retention; and
- updates to these guides.

Review the documentation whenever commands, dependency tools, environment variables, output locations, or CI behavior change. Outdated onboarding documentation is itself a test-infrastructure defect.

