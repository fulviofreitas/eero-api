# eero-api documentation site

Source of [eero-api-docs.pages.dev](https://eero-api-docs.pages.dev/), built with
[Astro](https://astro.build/) + [Starlight](https://starlight.astro.build/) and deployed to
Cloudflare Pages by [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml) on every
push to `master`.

## Develop

Requires Node `>=22.23.4` (see `engines` in `package.json`).

```bash
cd docs
npm ci
npm run dev       # http://localhost:4321
npm run build     # static output in docs/dist/ (includes the Pagefind search index)
npm run preview   # serve docs/dist/ locally
```

## Dependency overrides

`package.json` overrides `css-select` and `css-what` for `svgo` (an Astro dependency) because
`svgo` 4.1.0 pins older major versions with known security advisories. When a release includes
[svg/svgo#2357](https://github.com/svg/svgo/pull/2357) or an equivalent update, update the locked
`svgo` version to that release, and then remove the override.

## Layout

| Path | Contents |
|------|----------|
| `astro.config.mjs` | Site config and the explicit sidebar |
| `src/content/docs/` | Pages (Markdown/MDX); the file path is the URL |
| `src/content/docs/reference/client/` | `EeroClient` methods, one page per domain |
| `src/content/docs/reference/domains/` | `EeroAPI` domain classes, one page per attribute |
| `src/styles/custom.css` | Accent colour |
| `public/` | Static files copied as-is |

## Writing rules

- Every documented symbol must exist in `src/eero/`; signatures must match the code exactly.
- Use placeholders only: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID` (hyphens, not
  underscores: the SDK rejects underscores in IDs), MACs `00:00:5e:00:53:xx`, IPs `192.0.2.x` /
  `2001:db8::`.
- Internal links are root-absolute with a trailing slash, e.g. `/guides/networks/`.
- When the public API changes, update the matching pages under `reference/client/` and
  `reference/domains/`.
