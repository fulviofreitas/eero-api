# Documentation site: summary of changes

Adds a public documentation site for the SDK, built with Astro + Starlight and deployed to
Cloudflare Pages. This file lives in the docs project root, outside `src/content/docs/`, so it
is not published.

## What was added

| Path | Purpose |
|------|---------|
| `docs/` | Starlight project scaffolded from the official template (`npm create astro@latest -- --template starlight --no-git`). Package name `eero-api-docs`, `private: true`, `engines.node >=22.23.4` (Astro 7.4's own requirement). |
| `docs/astro.config.mjs` | `site: https://eero-api-docs.pages.dev`, no `base`; title, description, GitHub social link, edit links, Pagefind search, explicit sidebar, teal accent. |
| `docs/src/content/docs/` | 100 pages: getting started, installation, configuration, guides, FAQ, troubleshooting and the API reference. |
| `docs/src/styles/custom.css` | Accent colour for light and dark themes. |
| `.github/workflows/deploy.yml` | Builds `docs/` and deploys `docs/dist` with `cloudflare/wrangler-action` v4. |

Changed files:

- `README.md`: links to the documentation site (header and Docs section).
- `pyproject.toml`: black, isort, ruff and mypy explicitly exclude `docs/`. Only `[tool.*]` sections changed; package metadata is untouched.
- `.codacy.yml`: excludes `docs/package-lock.json`.

## Site structure

- **Getting Started**: Introduction, Quick start.
- **Installation**: pip, uv, from source; the `dev` extra; keyring backends on headless machines.
- **Configuration**: Authentication (OTP flow, session tokens, logout), Session persistence (keyring, file, chained, memory), Client options.
- **Guides**: Networks, Devices, Eero nodes, Profiles and schedules, Network settings (with the mesh-reboot warnings), Network targeting and caching, Error handling, Low-level `EeroAPI`, Logging and redaction.
- **API Reference**:
  - Curated pages: Overview (`eero.__all__`), `EeroClient`, `EeroAPI`, Exceptions, Error catalogue, Utilities.
  - Generated pages: 38 `EeroClient` method pages (all 211 async methods) and 38 domain pages (all 214 domain methods). These were generated from live introspection of the installed package, so the signatures are exact.
- **FAQ & Troubleshooting**.

## Verification

- `npm run build` builds 101 HTML pages, the Pagefind index and the sitemap.
- Every internal link and `#anchor` in `dist/` resolves (about 15,400 links checked).
- Each of the 100 sidebar entries returns 200 when served from the site root by `astro preview`.
- Every SDK symbol, keyword argument and import used in the pages exists in the package. Every example that shows output in a comment was run offline and matches.
- Every Python code block parses.
- Repository checks still pass with the new files present: `ruff check .`, `black --check .`, `isort --check-only`, `mypy src/`, and `pytest` (3746 passed).
- The workflow passes `zizmor` (the CI settings and the pedantic persona) and `actionlint`.
- Examples use only placeholders: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID`, `00:00:5e:00:53:xx`, `192.0.2.x`, `2001:db8::`.

## Deployment decisions

- **Branch:** `master` everywhere. It is the repository default branch (there is no `main`). The workflow triggers on `push` to `master` (plus `workflow_dispatch`) and deploys with `--branch=master`, which matches the Pages project's production branch, so every run is a production deploy.
- **Node:** version 24. Every 24.x release satisfies Astro's `>=22.23.4`; the newest 22.x is only one patch above that floor.
- **Wrangler:** pinned to `4.171.0` through `wranglerVersion`. All actions are pinned to a commit SHA, matching the other workflows.
- **No dependency cache:** zizmor flags caching in a job that publishes to production (cache poisoning).
- **Permissions:** `contents: read` and `deployments: write`, at job level. Auth uses only the `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` secrets. No wrangler config is committed.
- **Pages project:** `eero-api-docs` (subdomain `eero-api-docs.pages.dev`), created through the Cloudflare API as a Direct Upload project with no Git integration and production branch `master`. In CI, wrangler does not create a missing project.

## SDK findings while documenting (not fixed here)

1. `get_retries`, `accept_language` and `send_legacy_cookie` reach only `api.auth`. `EeroAPI.__init__` passes them to `AuthAPI` alone, and domain APIs inherit only `user_agent`. Retries therefore never apply to data reads. The docs state this as a caution.
2. `_HEADER_VALUE_RE` (`^[\x20-\x7E]*$` used with `re.match`) accepts a single trailing `\n`, so `set_session_token("tok\n")` and header values ending in one newline pass validation. Using `fullmatch` or `\Z` would close this. The docs advise stripping values first.
3. The `ProfilesAPI.set_profile_devices` docstring example calls `api.set_profile_devices(...)`. It should be `api.profiles.set_profile_devices(...)`.
4. `eero.const.CACHE_TIMEOUT` is unused (the client default is a literal `60`), and `pydantic` is a declared dependency that nothing imports.
5. Two places in `wiki/` are stale:
   - The `BaseAPI` and `AuthAPI` constructor signatures in `API-Reference.md` omit `user_agent`.
   - `Configuration.md` says the User-Agent is not configurable.
6. `[project.urls] Documentation` still points at the GitHub wiki. It could point at the new site in a later release.

## Maintenance

When the public API changes, update the matching pages under `reference/client/` and
`reference/domains/`, and keep the guides' examples in sync. A script that regenerates those
pages from introspection, run in CI, would stop them drifting.
