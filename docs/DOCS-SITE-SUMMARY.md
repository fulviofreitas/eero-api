# Documentation site: summary of changes

The SDK documentation is a Starlight site in `docs/`, deployed to Cloudflare Pages at
<https://eero-api-docs.pages.dev/>. This file lives in the docs project root, outside
`src/content/docs/`, so the site doesn't publish it.

The site replaces the GitHub wiki. The `wiki/` directory and the workflow that synced it are
removed.

## Design

- **Look:** a dark-first developer-tool theme. The accent is green (`#2ee59d` in dark mode,
  `#047857` in light mode, for contrast), with a cyan secondary color. Headings use Space Grotesk,
  body text uses Inter, and code uses JetBrains Mono. The fonts are bundled, so pages make no
  third-party font requests.
- **Home page:** a hero with a runnable example, pip and uv install commands with copy buttons,
  and cards that link to the main tasks.
- **Logo and favicon:** an original mark, a command prompt chevron joined to mesh nodes.
- **Code blocks:** Expressive Code with GitHub light and dark themes, file-name tabs, and copy
  buttons.
- **Reference tags:** colored labels on each method, such as `write`, `restarts mesh`,
  `cached`, `auto network`, `unverified write`, and `deprecated`. The labels are text, so the
  meaning doesn't depend on color.

## Structure

| Section | Pages |
|---|---|
| Start here | Introduction, Installation, Quick start |
| Configure | Authentication, Session persistence, Client options |
| Guides | Networks, Devices, Eero nodes, Profiles and schedules, Network settings, Targeting and caching, Error handling, Low-level `EeroAPI`, Logging and redaction, Recipes |
| Reference | Overview, `EeroClient`, 38 `EeroClient` method pages, `EeroAPI`, 38 domain pages, Raw response format, Exceptions, Error catalog, Utilities |
| Help | FAQ, Troubleshooting |
| Project | Migration guide, Deprecations, Contributing, Use with AI agents, Changelog (link) |

The two generated groups in the reference are collapsed in the sidebar, so the sidebar stays
short. Each method page opens with a summary table of its methods and tags, followed by one
section per method with the exact signature, a parameter table, the return value, and notes.

## Writing

Every page follows the Google developer documentation style guide: second person, active voice,
sentence-case headings, US spelling, numbered steps that start with a verb, descriptive link text,
and a defined term for each concept (for example, _eero_ for one access point and _mesh_ for the
network). Exact SDK identifiers and message strings are quoted unchanged, even where they use
British spelling.

## Support for AI agents

The `starlight-llms-txt` plugin publishes machine-readable versions of the docs:

- `/llms.txt`: an index of the site.
- `/llms-full.txt`: every page as plain Markdown.
- `/llms-small.txt`: a condensed version.
- `/_llms-txt/guides.txt` and `/_llms-txt/api-reference.txt`: one file for each half of the
  site.

The **Use with AI agents** page explains which file to give an agent and why.

## Other changes in the repository

- `README.md`: the Docs section links to the site and to `llms.txt`. The wiki links are gone.
- `pyproject.toml`: `[project.urls] Documentation` points to the site. Black, isort, ruff, and
  mypy exclude `docs/`.
- `.github/workflows/ci.yml`: the docs-only change filter matches `docs/` alone.
- `.github/CONTRIBUTING.md`: links to the contributing page on the site, and states the Python
  3.12 and Node.js requirements.
- `src/eero/client.py`: a comment that referred to a wiki page now refers to the docs site.

## Verification

- `npm run build` builds 107 HTML pages, the Pagefind search index, the sitemap, and the
  `llms.txt` files.
- Every internal link and `#anchor` in `dist/` resolves (17,314 links checked).
- Every SDK symbol, keyword argument, and import used in the pages exists in the package.
- Pages were checked in light mode, dark mode, and at a 375-pixel viewport width, which has no
  horizontal scrolling.
- Examples use only placeholders: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID`,
  `00:00:5e:00:53:xx`, `192.0.2.x`, and `2001:db8::`.
- Repository checks pass: `ruff check .`, `black --check`, `isort --check-only`, `mypy src/`, and
  `pytest` (3,746 passed).

## Deployment

- **Branch:** `master`, the repository default branch. The workflow runs on a push to `master`
  or by `workflow_dispatch`, and deploys with `--branch=master`, the production branch of the
  Pages project.
- **Workflow:** `.github/workflows/deploy.yml` builds `docs/` on Node.js 24 and deploys
  `docs/dist` with `cloudflare/wrangler-action` (Wrangler pinned to 4.171.0). Every action is
  pinned to a commit SHA.
- **Permissions and secrets:** the job has `contents: read` and `deployments: write`. It
  authenticates with the `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` repository secrets.
  No Wrangler configuration is committed.
- **No dependency cache:** caching in a job that publishes to production risks cache poisoning.
- **Pages project:** `eero-api-docs`, a Direct Upload project with no Git integration.

## SDK findings while documenting

These issues aren't fixed in this change:

1. `get_retries`, `accept_language`, and `send_legacy_cookie` reach only `api.auth`.
   `EeroAPI.__init__` passes them to `AuthAPI` alone, so retries never apply to data reads. The
   docs state this in a caution.
2. `_HEADER_VALUE_RE` (`^[\x20-\x7E]*$`, used with `re.match`) accepts one trailing `\n`, so
   `set_session_token("tok\n")` passes validation. Using `fullmatch` or `\Z` would close this.
   The docs advise stripping values first.
3. The docstring example for `ProfilesAPI.set_profile_devices` calls
   `api.set_profile_devices(...)`. It should call `api.profiles.set_profile_devices(...)`.
4. `eero.const.CACHE_TIMEOUT` is unused (the client default is a literal `60`), and nothing
   imports `pydantic`, although it's a declared dependency.
5. Some docstrings use British spelling. The generated reference pages were edited to US
   spelling, so regenerating them from docstrings reintroduces the British forms unless the
   docstrings change too.

## Maintenance

The 76 reference pages under `reference/client/` and `reference/domains/` were generated from
introspection of the installed package and then edited. The generator isn't part of this
repository. When the public API changes, update the matching pages by hand, or add a generator
that runs in CI so that the pages can't drift from the code.
