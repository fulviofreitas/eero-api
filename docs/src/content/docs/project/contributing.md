---
title: Contributing
description: Set up an eero-api development environment, run the checks that CI enforces, follow the code, commit, and sign-off conventions, and preview changes to this documentation site.
---

Set up a development copy of eero-api, make a change that passes the same checks as CI, and open a pull request. This page also explains how to work on this documentation site.

## Prerequisites

- Python 3.12 or later. CI tests Python 3.12, 3.13, and 3.14.
- Git.
- [uv](https://docs.astral.sh/uv/) or pip.
- Node.js 22.23.4 or later, only if you work on the documentation site.

## Set up a development environment

1. Fork the [eero-api repository](https://github.com/fulviofreitas/eero-api) on GitHub, and clone your fork:

   ```bash
   git clone https://github.com/YOUR-GITHUB-USERNAME/eero-api.git
   cd eero-api
   ```

2. Install the package in editable mode with the development tools. With uv:

   ```bash
   uv sync --extra dev
   ```

   Or with pip, in a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate    # on Windows: .venv\Scripts\activate
   pip install -e ".[dev]"
   ```

   The `dev` extra installs pytest, pytest-asyncio, pytest-cov, Black, isort, mypy, Ruff, rich, click, and Commitizen.

3. Create a branch from `master`:

   ```bash
   git checkout -b feat/my-change
   ```

If you use uv, prefix the commands on this page with `uv run`, for example `uv run pytest`.

## Run the checks

Run these commands before you open a pull request. CI runs equivalent checks through shared workflow actions, and a failure in any of them blocks the merge.

```bash
pytest                          # the full test suite
ruff check src/ tests/          # lint
black --check src/ tests/       # formatting; run without --check to fix
isort --check-only src/ tests/  # import order; run without --check-only to fix
mypy src/                       # type checking
```

CI runs its jobs in this order:

1. **Commit lint** checks that every commit message follows [Conventional Commits](#write-commit-messages). If it fails, every later job is skipped.
2. **Lint and format** checks `src/` and `tests/`.
3. **Type check**, **security scan**, and **tests** run in parallel. The security scan runs Semgrep with the `p/python` and `p/security-audit` rule sets on `src/`. The tests run on Python 3.12, 3.13, and 3.14.
4. **CI success** passes only when every job passed.

A pull request that changes only documentation, such as files under `docs/` or Markdown files at the root of the repository, runs commit lint only.

To run the security scan locally, install Semgrep and run:

```bash
semgrep --config p/python --config p/security-audit src/
```

Other useful test commands:

```bash
pytest tests/api/                              # unit tests only
pytest tests/integration/                      # integration tests only
pytest --cov=eero --cov-report=term-missing    # coverage report
pytest -k "auth and login"                     # tests whose names match
pytest -x -v                                   # stop at the first failure, verbose
```

## Write tests

Tests mirror the source layout: `tests/api/test_<domain>.py` tests `src/eero/api/<domain>.py`.

- Mock only at the network boundary. Don't mock the SDK's own modules.
- pytest-asyncio runs in auto mode, so an `async def test_...` function needs no decorator.
- Use `AsyncMock` for coroutines and async context managers, and `MagicMock` for synchronous dependencies.
- Never call the real Eero API. No test can depend on a real account, a real token, or network access.
- Cover failure paths as well as the success path: authentication errors, rate limits, timeouts, and malformed or partial responses.
- Build fixtures as realistic `{"meta": ..., "data": ...}` envelopes, because that's what every method returns. See [Raw response format](/reference/raw-responses/).

## Follow the code conventions

- **Async for all network operations.** Every method that calls the API is a coroutine.
- **Raw responses.** Every API method returns the unchanged response as `Dict[str, Any]`. Don't add parsing, reshaping, or model classes; that's the caller's job.
- **Composition over inheritance.** New functionality is a domain class that `EeroAPI` composes, not a deeper class hierarchy.
- **One domain per module.** `src/eero/api/<domain>.py` holds one focused class.
- **`network_id` placement.** It's the required first argument on `EeroAPI` domain methods and an optional trailing argument on `EeroClient` methods.
- **Naming.** Use `snake_case` for functions and modules, `PascalCase` for classes, and `SCREAMING_SNAKE_CASE` for constants.
- **No secrets in logs.** Log through the helpers in `src/eero/logging.py`. See [Logging and redaction](/guides/logging-and-redaction/).
- **Verified writes.** A write that isn't verified against a live network must log a warning before the SDK sends it, and so must a write that's confirmed to restart every eero. Never add automatic retries to a write.

## Add a domain API

1. Create `src/eero/api/<domain>.py` with a class that extends `AuthenticatedAPI`.
2. Register the class as an attribute of `EeroAPI` in `src/eero/api/__init__.py`.
3. If the domain is useful to most callers, add thin `EeroClient` wrappers in `src/eero/client.py`. Keep `network_id` as the optional trailing argument.
4. Add tests under `tests/api/`.
5. Document the new methods. Add or update the pages under `reference/client/` and `reference/domains/` on this site, and add a guide section if the domain needs one. See [Work on the documentation site](#work-on-the-documentation-site).

## Write commit messages

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), in the form `<type>(<scope>): <description>`:

```text
feat(devices): add a filter for wired devices
fix(auth): keep the stored session when verification fails
docs: correct the caching example
```

Releases are automated from commit messages, so the type decides the next version:

| Type | Meaning | Version change |
|---|---|---|
| `feat` | A new feature | Minor, such as 8.4.0 to 8.5.0 |
| `fix`, `perf` | A bug fix or a performance improvement | Patch, such as 8.5.2 to 8.5.3 |
| `docs`, `style`, `refactor`, `test`, `build`, `ci`, `chore`, `revert` | Other changes | None |
| Any type with `!`, such as `feat!:`, or a `BREAKING CHANGE:` footer | A breaking change | Major, such as 8.5.3 to 9.0.0 |

For a guided prompt, run `cz commit`.

## Sign off your commits

Every commit needs a `Signed-off-by:` line that certifies the [Developer Certificate of Origin](https://developercertificate.org/) (DCO). A DCO check blocks any pull request that contains a commit without one.

To sign off, commit with `-s`:

```bash
git commit -s -m "feat(devices): add a filter for wired devices"
```

Git adds `Signed-off-by: Your Name <you@example.com>` from your `user.name` and `user.email` settings. The sign-off must match the commit author.

If you forgot to sign off the last `N` commits, add the line and update your branch:

```bash
git rebase --signoff HEAD~N
git push --force-with-lease
```

## Open a pull request

1. Push your branch to your fork, and open a pull request against `master`.
2. Give the pull request a Conventional Commits title. Pull requests are squash-merged, so the title becomes the commit message.
3. Wait for CI, and address review comments.

Before you request a review, check that:

- The tests, lint, formatting, and type checks pass locally.
- The documentation matches your change.
- Every commit message follows Conventional Commits and is signed off.

## How releases work

Releases are automated. When a push to `master` passes CI, the release workflow reads the commits since the last release, picks the version from their types, updates the version and `CHANGELOG.md`, tags the release, creates a GitHub release, and publishes the package to PyPI. A push that contains only `docs`, `chore`, `ci`, or similar commits doesn't create a release.

Maintainers can also start the **Release** workflow by hand from the GitHub Actions tab, optionally in dry-run mode.

## Work on the documentation site

This site is built with [Astro](https://astro.build/) and [Starlight](https://starlight.astro.build/). Its source is in the `docs/` directory of the repository. Every push to `master` deploys it.

### Preview the site

1. Install Node.js 22.23.4 or later.
2. Install the dependencies and start the development server:

   ```bash
   cd docs
   npm ci
   npm run dev
   ```

3. Open `http://localhost:4321` in your browser. The page reloads when you save a file.
4. Before you open a pull request, run `npm run build`. CI doesn't build the site for a pull request that changes only documentation, so the build is your check for broken pages.

To serve the built site, run `npm run preview`.

### Where pages live

| Path in `docs/` | Contents |
|---|---|
| `src/content/docs/` | Every page, in Markdown or MDX. The file path is the URL: `guides/networks.md` is served at `/guides/networks/`. |
| `src/content/docs/reference/client/` | `EeroClient` methods, one page per domain |
| `src/content/docs/reference/domains/` | `EeroAPI` domain classes, one page per attribute |
| `astro.config.mjs` | Site configuration and the sidebar. The sidebar is explicit, so add a new page to it. |
| `public/` | Static files, copied as they are |

### Writing rules

- Every symbol on the site must exist in `src/eero/`, and every signature must match the code exactly.
- When the public API changes, update the matching pages under `reference/client/` and `reference/domains/` in the same pull request.
- Use only placeholder data: `you@example.com`, `+15555550100`, IDs such as `YOUR-NETWORK-ID` (the SDK rejects IDs that start with a character other than a letter or digit, such as `<id>`), MAC addresses `00:00:5e:00:53:xx`, and IP addresses `192.0.2.x` and `2001:db8::`.
- Write internal links as root-absolute paths with a trailing slash, such as `/guides/networks/`.
- Make code examples complete and runnable: include the imports, an `async def main()`, and `asyncio.run(main())`.
- Follow the [Google developer documentation style guide](https://developers.google.com/style): sentence-case headings, second person, present tense, and active voice.

## Get help

Open an [issue](https://github.com/fulviofreitas/eero-api/issues) to report a bug or ask a question. Be respectful and constructive in every interaction.
