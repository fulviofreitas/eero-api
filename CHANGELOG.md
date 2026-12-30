# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [8.5.6](https://github.com/fulviofreitas/eero-api/compare/v8.5.5...v8.5.6) (2026-12-30)

### 🐛 Bug Fixes

* **api:** correct write warnings after live tests of settings writes ([#260](https://github.com/fulviofreitas/eero-api/issues/260)) ([157f54c](https://github.com/fulviofreitas/eero-api/commit/157f54c3d0ab7c67a5d065f76ba2596ad756258b))

## [8.5.5](https://github.com/fulviofreitas/eero-api/compare/v8.5.4...v8.5.5) (2026-12-30)

### 🐛 Bug Fixes

* **cache:** canonicalise network id in eero and device cache keys ([#252](https://github.com/fulviofreitas/eero-api/issues/252)) ([6e96929](https://github.com/fulviofreitas/eero-api/commit/6e969298c7f1c6b5d3029f25765eedfdc97c7f08))

### 📚 Documentation

* fit code blocks better on phones ([#256](https://github.com/fulviofreitas/eero-api/issues/256)) ([60b16d9](https://github.com/fulviofreitas/eero-api/commit/60b16d931cdf4e83b6cce567294275a985d76121))
* remove unused font feature settings ([#257](https://github.com/fulviofreitas/eero-api/issues/257)) ([a21e8b0](https://github.com/fulviofreitas/eero-api/commit/a21e8b0d847213d761683840652677c3a65230d4))

## [8.5.4](https://github.com/fulviofreitas/eero-api/compare/v8.5.3...v8.5.4) (2026-12-28)

### 🐛 Bug Fixes

* **api:** confine reservation and forward envelope URLs to their family ([#238](https://github.com/fulviofreitas/eero-api/issues/238)) ([0c7f1b9](https://github.com/fulviofreitas/eero-api/commit/0c7f1b92c6d41b12ad7901551b277ab89e474126))

### 📚 Documentation

* add Starlight documentation site deployed to Cloudflare Pages ([469e261](https://github.com/fulviofreitas/eero-api/commit/469e2618cdad3b799909436bcddd9ae60366ca5a))
* redesign documentation site and retire the wiki ([9a1c56f](https://github.com/fulviofreitas/eero-api/commit/9a1c56fbc1e5f352be384d468621bfc5e03ad6f8))

## [8.5.3](https://github.com/fulviofreitas/eero-api/compare/v8.5.2...v8.5.3) (2026-12-03)

### 🐛 Bug Fixes

* **power-saving:** send capitalised day names, mark 2026-12-03 verified writes ([#223](https://github.com/fulviofreitas/eero-api/issues/223)) ([62a88f8](https://github.com/fulviofreitas/eero-api/commit/62a88f8737424a44675b231ba9efb44c78656e98))

## [8.5.2](https://github.com/fulviofreitas/eero-api/compare/v8.5.1...v8.5.2) (2026-12-03)

### 🐛 Bug Fixes

* **cache:** remove expired and cleared entries instead of leaving placeholders ([#219](https://github.com/fulviofreitas/eero-api/issues/219)) ([0c06ae0](https://github.com/fulviofreitas/eero-api/commit/0c06ae0be7b1d78e8badd2b6e5d6a52e898976ac)), closes [#211](https://github.com/fulviofreitas/eero-api/issues/211)

## [8.5.1](https://github.com/fulviofreitas/eero-api/compare/v8.5.0...v8.5.1) (2026-12-03)

### 🐛 Bug Fixes

* **networks:** handle the nested networks container in get_networks() ([#218](https://github.com/fulviofreitas/eero-api/issues/218)) ([07c7da8](https://github.com/fulviofreitas/eero-api/commit/07c7da8fb8faa7ac4a5834b970b71363dda7bcf7)), closes [#209](https://github.com/fulviofreitas/eero-api/issues/209) [#210](https://github.com/fulviofreitas/eero-api/issues/210)

## [8.5.0](https://github.com/fulviofreitas/eero-api/compare/v8.4.4...v8.5.0) (2026-12-01)

### ✨ Features

* **dns-policies:** add profile content-filter read and setter ([#214](https://github.com/fulviofreitas/eero-api/issues/214)) ([ff0d296](https://github.com/fulviofreitas/eero-api/commit/ff0d296cb1de6ad66543cfeec0648dc371b7bba4)), closes [#174](https://github.com/fulviofreitas/eero-api/issues/174)

## [8.4.4](https://github.com/fulviofreitas/eero-api/compare/v8.4.3...v8.4.4) (2026-12-01)

### 🐛 Bug Fixes

* **schedule:** read via profile, capitalise days, merge updates ([#213](https://github.com/fulviofreitas/eero-api/issues/213)) ([800ba18](https://github.com/fulviofreitas/eero-api/commit/800ba185e5ab019a51bf73c43d9dc96b0b3026e2)), closes [#172](https://github.com/fulviofreitas/eero-api/issues/172)

## [8.4.3](https://github.com/fulviofreitas/eero-api/compare/v8.4.2...v8.4.3) (2026-12-01)

### 🐛 Bug Fixes

* **sqm:** send set_sqm as a flat JSON body ([#212](https://github.com/fulviofreitas/eero-api/issues/212)) ([c5317d3](https://github.com/fulviofreitas/eero-api/commit/c5317d3edc56dbda1b9a567b9442270d12397add)), closes [#173](https://github.com/fulviofreitas/eero-api/issues/173)

## [8.4.2](https://github.com/fulviofreitas/eero-api/compare/v8.4.1...v8.4.2) (2026-12-01)

### 🐛 Bug Fixes

* drop the networks cache entry instead of zeroing its timestamp ([#208](https://github.com/fulviofreitas/eero-api/issues/208)) ([01001a5](https://github.com/fulviofreitas/eero-api/commit/01001a5df0f1e50df44d84894379dccb78228be9))
* include admin networks from /account in get_networks() ([#207](https://github.com/fulviofreitas/eero-api/issues/207)) ([d3130dc](https://github.com/fulviofreitas/eero-api/commit/d3130dca112f9002e31bcc5527272680de836ae0)), closes [#199](https://github.com/fulviofreitas/eero-api/issues/199)

## [8.4.1](https://github.com/fulviofreitas/eero-api/compare/v8.4.0...v8.4.1) (2026-10-20)

### 🐛 Bug Fixes

* **burst:** mark create_burst_reporter as live-verified and drop its warning ([#191](https://github.com/fulviofreitas/eero-api/issues/191)) ([b34fef6](https://github.com/fulviofreitas/eero-api/commit/b34fef6b29ebd2c557319ab004213954133be5e7))

## [8.4.0](https://github.com/fulviofreitas/eero-api/compare/v8.3.0...v8.4.0) (2026-10-17)

### ✨ Features

* **client:** expose burst, reboot, blacklist, bedtime, support, auth and DNS-policy helpers ([#190](https://github.com/fulviofreitas/eero-api/issues/190)) ([38e40d5](https://github.com/fulviofreitas/eero-api/commit/38e40d5717a53194bf2319fd42b2c24025906f1f))

### 📚 Documentation

* list the Home Assistant integration and new projects using eero-api ([a975198](https://github.com/fulviofreitas/eero-api/commit/a97519870069de188ed7a18410d3b01d6a06d2cf))

## [8.3.0](https://github.com/fulviofreitas/eero-api/compare/v8.2.0...v8.3.0) (2026-10-11)

### ✨ Features

* **client:** expose set_hide_5g and set_preferred_update_hour on EeroClient ([f62e6da](https://github.com/fulviofreitas/eero-api/commit/f62e6dae31f5001f7305ce18c813a7484c1c492a))

## [8.2.0](https://github.com/fulviofreitas/eero-api/compare/v8.1.10...v8.2.0) (2026-10-11)

### ✨ Features

* add get_account, set_preferred_update_hour, and set_hide_5g ([#167](https://github.com/fulviofreitas/eero-api/issues/167)) ([cf542de](https://github.com/fulviofreitas/eero-api/commit/cf542de70e6fe895ca689b29c407f9169fddc946))

### 📚 Documentation

* **changelog:** remove the duplicated 8.1.8 section and note the skipped PyPI upload [skip ci] ([2324f75](https://github.com/fulviofreitas/eero-api/commit/2324f75e90f535d760c44a93270cb003f89e6a9c))

## [8.1.10](https://github.com/fulviofreitas/eero-api/compare/v8.1.9...v8.1.10) (2026-10-10)

### ⚡ Performance

* **auth:** run blocking credential storage I/O off the event loop ([25cddd1](https://github.com/fulviofreitas/eero-api/commit/25cddd1f3fe7139fa3640aa677240082942a4269)), closes [#183](https://github.com/fulviofreitas/eero-api/issues/183) [#183](https://github.com/fulviofreitas/eero-api/issues/183) [#171](https://github.com/fulviofreitas/eero-api/issues/171) [#142](https://github.com/fulviofreitas/eero-api/issues/142)

## [8.1.9](https://github.com/fulviofreitas/eero-api/compare/v8.1.8...v8.1.9) (2026-10-10)

### 🐛 Bug Fixes

* **cache:** canonical device keys, profile-device invalidation, session reset ([aa288c0](https://github.com/fulviofreitas/eero-api/commit/aa288c09f9f1838e07ed15e811f5bb7479e1d7dc)), closes [#168](https://github.com/fulviofreitas/eero-api/issues/168)

## [8.1.8](https://github.com/fulviofreitas/eero-api/compare/v8.1.7...v8.1.8) (2026-10-10)

> Note: the first release run for 8.1.8 failed after tagging, so 8.1.8 was never uploaded to PyPI; its changes ship in 8.1.9.

### 🐛 Bug Fixes

* **auth:** make unpersisted credential saves visible and clean up storage ([09a2d51](https://github.com/fulviofreitas/eero-api/commit/09a2d5156dfbe148dd8dc9fb1d3cce31fa8dd7fd))
* **client:** route get_account through AccountAPI and surface discovery errors ([593eeb2](https://github.com/fulviofreitas/eero-api/commit/593eeb27a9936250cf411d43429739117d9fe820)), closes [#170](https://github.com/fulviofreitas/eero-api/issues/170) [#142](https://github.com/fulviofreitas/eero-api/issues/142)

## [8.1.7](https://github.com/fulviofreitas/eero-api/compare/v8.1.6...v8.1.7) (2026-10-10)

### 🐛 Bug Fixes

* **api:** reject invalid names and flags in network and guest setters ([f94127f](https://github.com/fulviofreitas/eero-api/commit/f94127fb8c9c1ae45637a3e8776fc25020207054)), closes [#166](https://github.com/fulviofreitas/eero-api/issues/166)

## [8.1.6](https://github.com/fulviofreitas/eero-api/compare/v8.1.5...v8.1.6) (2026-10-10)

### 🐛 Bug Fixes

* **api:** reject invalid Wi-Fi passwords before sending requests ([5be91f8](https://github.com/fulviofreitas/eero-api/commit/5be91f8aa202b28025c20d61623b387249ebfa21))

## [8.1.5](https://github.com/fulviofreitas/eero-api/compare/v8.1.4...v8.1.5) (2026-10-10)

### 🐛 Bug Fixes

* **cache:** reject cache fills from reads overtaken by invalidation ([dd82fdf](https://github.com/fulviofreitas/eero-api/commit/dd82fdfd9959ff9274fad0095a959ce0bfc7be86))

## [8.1.4](https://github.com/fulviofreitas/eero-api/compare/v8.1.3...v8.1.4) (2026-10-10)

### 🐛 Bug Fixes

* **auth:** preserve stored sessions until login verification succeeds ([931b425](https://github.com/fulviofreitas/eero-api/commit/931b42554ed819be4644a9342140647e889b9f48))

## [8.1.3](https://github.com/fulviofreitas/eero-api/compare/v8.1.2...v8.1.3) (2026-10-10)

### 🐛 Bug Fixes

* **api:** compare the full origin before resolving URLs or attaching credentials ([9218d24](https://github.com/fulviofreitas/eero-api/commit/9218d24910d20d60addf3543131ca651d089847d))
* **api:** confine caller paths to the template family and harden version pinning ([3897c38](https://github.com/fulviofreitas/eero-api/commit/3897c381d34c0519704de5e22bb00b3cbf76f821)), closes [#102](https://github.com/fulviofreitas/eero-api/issues/102)

## [8.1.2](https://github.com/fulviofreitas/eero-api/compare/v8.1.1...v8.1.2) (2026-10-10)

### 🐛 Bug Fixes

* **api:** typed errors for bad response bodies; status and Retry-After on auth/rate-limit errors ([c876430](https://github.com/fulviofreitas/eero-api/commit/c87643080a7cd4a0af334385a0b055e053e3ab00))

## [8.1.1](https://github.com/fulviofreitas/eero-api/compare/v8.1.0...v8.1.1) (2026-10-10)

### 🐛 Bug Fixes

* **logging:** redact nested containers and extra, hide token from repr, keep URLs out of WARNING+ ([c0f907d](https://github.com/fulviofreitas/eero-api/commit/c0f907dad8df858008585978995e294effb6a14f))

## [8.1.0](https://github.com/fulviofreitas/eero-api/compare/v8.0.7...v8.1.0) (2026-10-10)

### ✨ Features

* **api:** re-enterable sessions with close(), per-call timeout on data-usage reads ([e7bec3f](https://github.com/fulviofreitas/eero-api/commit/e7bec3f8ba9e790d7a038eb33ea8eaa3621befa6))

## [8.0.7](https://github.com/fulviofreitas/eero-api/compare/v8.0.6...v8.0.7) (2026-10-10)

### 🐛 Bug Fixes

* **api:** enforce write version pins after resolving network URLs ([bb35726](https://github.com/fulviofreitas/eero-api/commit/bb357268c05057d01c6c6a49aa74f4afdf8775bf))

## [8.0.6](https://github.com/fulviofreitas/eero-api/compare/v8.0.5...v8.0.6) (2026-10-06)

### 🐛 Bug Fixes

* **blacklist:** mark add_to_blacklist as live-verified and drop the uncharacterised-write warning ([#140](https://github.com/fulviofreitas/eero-api/issues/140)) ([bf86102](https://github.com/fulviofreitas/eero-api/commit/bf861029a1dc034a03fbeb7cab6e77cc37ad1b61))

## [8.0.5](https://github.com/fulviofreitas/eero-api/compare/v8.0.4...v8.0.5) (2026-09-29)

### 🐛 Bug Fixes

* **client:** current client version string, DHCP "custom" mode, string network ids ([#138](https://github.com/fulviofreitas/eero-api/issues/138)) ([04bba19](https://github.com/fulviofreitas/eero-api/commit/04bba199fdc11ad22b03b72e25e512cdaa5d8540)), closes [#137](https://github.com/fulviofreitas/eero-api/issues/137) [135/#136](https://github.com/135/eero-api/issues/136) [#136](https://github.com/fulviofreitas/eero-api/issues/136) [#135](https://github.com/fulviofreitas/eero-api/issues/135) [#135](https://github.com/fulviofreitas/eero-api/issues/135) [#135](https://github.com/fulviofreitas/eero-api/issues/135) [#135](https://github.com/fulviofreitas/eero-api/issues/135) [#135](https://github.com/fulviofreitas/eero-api/issues/135) [#136](https://github.com/fulviofreitas/eero-api/issues/136) [#135](https://github.com/fulviofreitas/eero-api/issues/135) [#136](https://github.com/fulviofreitas/eero-api/issues/136) [#137](https://github.com/fulviofreitas/eero-api/issues/137)

## [8.0.4](https://github.com/fulviofreitas/eero-api/compare/v8.0.3...v8.0.4) (2026-09-24)

### 🐛 Bug Fixes

* **api:** chain JSON parse errors, harden CI interpolation, and clear Codacy findings ([#134](https://github.com/fulviofreitas/eero-api/issues/134)) ([cc5580a](https://github.com/fulviofreitas/eero-api/commit/cc5580a9b5a19d9861808d53747fdda09eeda826))

## [8.0.3](https://github.com/fulviofreitas/eero-api/compare/v8.0.2...v8.0.3) (2026-09-23)

### 🐛 Bug Fixes

* **auth:** verify primary storage writes before skipping the fallback in ChainedStorage.save() ([#132](https://github.com/fulviofreitas/eero-api/issues/132)) ([af151ef](https://github.com/fulviofreitas/eero-api/commit/af151ef5ed59e7eba86f5539235f99aef06e35b5)), closes [#131](https://github.com/fulviofreitas/eero-api/issues/131) [#131](https://github.com/fulviofreitas/eero-api/issues/131)
* **ci:** raise commitlint header-max-length to fit squash-merge PR suffixes ([#133](https://github.com/fulviofreitas/eero-api/issues/133)) ([690e01e](https://github.com/fulviofreitas/eero-api/commit/690e01e3ae69fb445ecef284cd4b00d4932627cc))

## [8.0.2](https://github.com/fulviofreitas/eero-api/compare/v8.0.1...v8.0.2) (2026-09-21)

### 🐛 Bug Fixes

* **profiles:** warn on profile pause and rename, and align the wiki with the code ([cfd3940](https://github.com/fulviofreitas/eero-api/commit/cfd39406ef40f6d6e14d08ee4c649836c7e0b0f3))

## [8.0.1](https://github.com/fulviofreitas/eero-api/compare/v8.0.0...v8.0.1) (2026-09-21)

### 🐛 Bug Fixes

* **api:** validate every caller id before it enters a URL, and review follow-ups ([18f079d](https://github.com/fulviofreitas/eero-api/commit/18f079d871b215ab16eb81f5b488e2b27b87d2d7))

## [8.0.0](https://github.com/fulviofreitas/eero-api/compare/v7.0.0...v8.0.0) (2026-09-20)

### ⚠ BREAKING CHANGES

* session transport, auth encodings and the credential record change; dead surface is
removed; several signatures, write encodings and exception classes change. See wiki/Migration.md.

### ✨ Features

* converge the SDK on what the eero cloud API actually accepts (8.0.0) ([05a2b07](https://github.com/fulviofreitas/eero-api/commit/05a2b07547ab9036a0cdb9c9a98fd916e4cd4124))

## [7.0.0](https://github.com/fulviofreitas/eero-api/compare/v6.2.0...v7.0.0) (2026-09-12)

### ⚠ BREAKING CHANGES

* **dns:** DNS write methods now take effect. Callers of set_custom_dns,
set_dns_mode, clear_custom_dns or set_dns_caching previously received a success
response while nothing changed on the network; those calls now alter real
configuration. Review any code that calls them before upgrading.
* **dns:** set_dns_mode("auto") and clear_custom_dns now switch the mode
selector to automatic and retain the stored servers, rather than sending an
empty server list. Passing more than 2 servers for one address family, or a
value that is not a valid IP literal of the expected family, now raises
EeroValidationException instead of being silently truncated or forwarded. An
unrecognised DNS mode raises EeroValidationException instead of returning a
fabricated {"meta": {"code": 400}} response.

* docs(wiki): correct the DNS surface for the write-path fix

The wiki described a DNS API that never worked. Updates every page that made a
statement the fix in b7d822b falsifies, and documents the real data model.

API-Reference
- Remove the "no EeroClient wrapper for clear_custom_dns()/set_ipv6_dns()" note
  and the matching cells in the DnsAPI table; both wrappers now exist
- Add set_custom_dns_ipv4, set_custom_dns_ipv6 and the family argument on
  clear_custom_dns to both the EeroClient and DnsAPI tables
- Document the data model: per-family mode selectors, the asymmetric shapes
  (dns.custom.ips vs ipv6.name_servers.custom), fully expanded IPv6 storage,
  non-destructive clearing, and the 2-per-family cap
- Warn that set_ipv6_dns is the ipv6_upstream toggle, not IPv6 DNS

Error-Handling
- The EeroValidationException row enumerated its raise sites exhaustively and
  was falsified by the new DNS validation; list the DNS sites

Migration
- New v6.x -> v7.0.0 section leading with the consequence that matters: these
  methods were no-ops and now take effect, so call sites need review before
  upgrading. Covers the truncation-to-raise change, auto vs empty-list, the
  fabricated 400, the new IPv6 support and the real response paths
- Add a grep bullet and bump the pin example

Python-API, Examples
- Replace the two-IPv4 snippet with dual-stack usage, per-family writes and
  non-destructive clearing
- Add a Dual-Stack Custom DNS example that reads back and compares via
  ipaddress, since a 200 does not prove a write applied

Troubleshooting
- New DNS section: writes that did nothing before v7.0.0, set_ipv6_dns not
  being a DNS method, read-back mismatches from IPv6 expansion or a mode of
  automatic, and newly raised EeroValidationException

Network-Targeting
- set_dns_mode no longer "silently" accepts a misplaced network ID; DNS methods
  now raise before sending. Add set_custom_dns and clear_custom_dns rows

### 🐛 Bug Fixes

* **dns:** write to the real API fields; add IPv6 and mode support ([#124](https://github.com/fulviofreitas/eero-api/issues/124)) ([e54c025](https://github.com/fulviofreitas/eero-api/commit/e54c0257257e820e9964aa66cc66f8f2fa792603)), closes [#123](https://github.com/fulviofreitas/eero-api/issues/123) [#123](https://github.com/fulviofreitas/eero-api/issues/123) [#125](https://github.com/fulviofreitas/eero-api/issues/125)

### 📚 Documentation

* **readme:** add confirmed eero-api dependents to Used By ([a8a895e](https://github.com/fulviofreitas/eero-api/commit/a8a895e1349465012a2f963841a26535433b4e2e))
* **readme:** list eero-dashboard in Used By section ([98a609f](https://github.com/fulviofreitas/eero-api/commit/98a609feccdcc5dd5951ddf27af44951bc6bebe3))
* **wiki:** add examples and logging pages, then reconcile the whole set ([05902af](https://github.com/fulviofreitas/eero-api/commit/05902afcac0f7fdb5ff1d852597ea87ba529ec0b))
* **wiki:** add the reference, migration and navigation pages ([684b6ef](https://github.com/fulviofreitas/eero-api/commit/684b6ef8f6c7a11d7d6825111bd1c32eb1f65947))
* **wiki:** correct Python API, Configuration, Home and Troubleshooting for v6.2.0 ([11e4ea4](https://github.com/fulviofreitas/eero-api/commit/11e4ea46caf3bb1039732102439f864822eddd32))
* **wiki:** document the core concepts the SDK had no pages for ([37f2f0b](https://github.com/fulviofreitas/eero-api/commit/37f2f0b9c7cafa38d133dd999035b66b3f6e4bff))

## [6.2.0](https://github.com/fulviofreitas/eero-api/compare/v6.1.0...v6.2.0) (2026-08-28)

### ✨ Features

* **client:** expose create_forward / delete_forward on EeroClient ([#122](https://github.com/fulviofreitas/eero-api/issues/122)) ([95a8786](https://github.com/fulviofreitas/eero-api/commit/95a878632c88fa8206265592656f4de2676addc5)), closes [#121](https://github.com/fulviofreitas/eero-api/issues/121)

## [6.1.0](https://github.com/fulviofreitas/eero-api/compare/v6.0.0...v6.1.0) (2026-08-28)

### ✨ Features

* **client:** expose create/update/delete reservation methods on EeroClient ([#120](https://github.com/fulviofreitas/eero-api/issues/120)) ([0ef4863](https://github.com/fulviofreitas/eero-api/commit/0ef4863a6b67c0ddcb8ce9f0f1a7dfc0e3e93618))

### ♻️ Refactoring

* **ci:** migrate issue-triage and draft-fix to workflow-arsenal reusables ([e59e043](https://github.com/fulviofreitas/eero-api/commit/e59e043b294294b0aa97171017887baf0ea648d4))

## [6.0.0](https://github.com/fulviofreitas/eero-api/compare/v5.0.13...v6.0.0) (2026-07-22)

### ⚠ BREAKING CHANGES

* **insights:** to any caller of get_insights(network_id), but since
that call was already 100% broken (400), nothing usable regresses.
Follow-up cleanup filed for eero-prometheus-exporter and eeroctl.

Refs #107.

### 🐛 Bug Fixes

* **insights:** make get_insights actually work — add required query params ([073ab2a](https://github.com/fulviofreitas/eero-api/commit/073ab2a95d65def6e6b9e694d7c4e0bc87ee8d18))

### ♻️ Refactoring

* **activity:** deprecate ActivityAPI — endpoints removed from Eero API ([22bb36a](https://github.com/fulviofreitas/eero-api/commit/22bb36a795ce55f220ae52ace68cb3e6b7dea5a5))

## [5.0.13](https://github.com/fulviofreitas/eero-api/compare/v5.0.12...v5.0.13) (2026-07-22)

### 🐛 Bug Fixes

* **blacklist:** correct add_to_blacklist payload and rename remove parameter ([87ffc8a](https://github.com/fulviofreitas/eero-api/commit/87ffc8aab44a103f4317cfdf5495e8dce5eed750)), closes [#110](https://github.com/fulviofreitas/eero-api/issues/110)
* **devices:** block_device now routes through /blacklist (issue [#109](https://github.com/fulviofreitas/eero-api/issues/109)) ([dcca132](https://github.com/fulviofreitas/eero-api/commit/dcca132e19883c9a004a94548099dbf9018d1b80))

### ♻️ Refactoring

* **devices:** deprecate set_device_priority (issue [#111](https://github.com/fulviofreitas/eero-api/issues/111)) ([091de92](https://github.com/fulviofreitas/eero-api/commit/091de920e96ca238275122b683a8436439b9bfc4))

## [5.0.12](https://github.com/fulviofreitas/eero-api/compare/v5.0.11...v5.0.12) (2026-07-21)

### 🐛 Bug Fixes

* **devices:** route mutation PUTs to /2.3 endpoint ([#108](https://github.com/fulviofreitas/eero-api/issues/108)) ([8dd7d5a](https://github.com/fulviofreitas/eero-api/commit/8dd7d5adcc0340a73def47a3da082df06b5622af)), closes [#109](https://github.com/fulviofreitas/eero-api/issues/109) [#111](https://github.com/fulviofreitas/eero-api/issues/111) [#110](https://github.com/fulviofreitas/eero-api/issues/110)

## [5.0.11](https://github.com/fulviofreitas/eero-api/compare/v5.0.10...v5.0.11) (2026-07-21)

### 🐛 Bug Fixes

* **ci:** suppress '[aw] No-Op Runs' tracker issue ([b9ac470](https://github.com/fulviofreitas/eero-api/commit/b9ac470ed502bec8ba414c3a22835631c8266951)), closes [#103](https://github.com/fulviofreitas/eero-api/issues/103)

## [5.0.10](https://github.com/fulviofreitas/eero-api/compare/v5.0.9...v5.0.10) (2026-07-21)

### 🐛 Bug Fixes

* **ci:** auth triage safe-outputs as ff-renovate App to trigger draft-fix ([1828ff5](https://github.com/fulviofreitas/eero-api/commit/1828ff517f60a00eab0a3f665216a25a3f241ac5))

## [5.0.9](https://github.com/fulviofreitas/eero-api/compare/v5.0.8...v5.0.9) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** switch triage model to gpt-4.1-mini + correct earlier claim ([f858694](https://github.com/fulviofreitas/eero-api/commit/f858694f550dabb046dd99a2f4157963d0936763))
* **ci:** use gpt-4o-mini (copilot-cli 1.0.63 rejects gpt-4.1-mini) ([c5fbad5](https://github.com/fulviofreitas/eero-api/commit/c5fbad59fefc5c25ea6f0d0662c097b2e219fa3f))

## [5.0.8](https://github.com/fulviofreitas/eero-api/compare/v5.0.7...v5.0.8) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** revert triage model to gpt-4o for copilot-cli 1.0.63 compat ([472701c](https://github.com/fulviofreitas/eero-api/commit/472701c9af6a4f681266490f36b58fbe685711f7))

## [5.0.7](https://github.com/fulviofreitas/eero-api/compare/v5.0.6...v5.0.7) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** recompile issue-triage with gh-aw v0.80.9 (pre-v0.82 behaviour) ([afb6dcf](https://github.com/fulviofreitas/eero-api/commit/afb6dcf4474ebaca57bdada8d266f0db27881fbd)), closes [#102](https://github.com/fulviofreitas/eero-api/issues/102)

## [5.0.6](https://github.com/fulviofreitas/eero-api/compare/v5.0.5...v5.0.6) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** attempt to disable tools.cli-proxy for issue-triage ([3359a59](https://github.com/fulviofreitas/eero-api/commit/3359a59325a075cb52e54aeae6c64419828b7497))

## [5.0.5](https://github.com/fulviofreitas/eero-api/compare/v5.0.4...v5.0.5) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** bump issue-triage model from gpt-4o to haiku ([3d0de44](https://github.com/fulviofreitas/eero-api/commit/3d0de44c1fd660976e40c53daccdf9777361b6bf)), closes [#102](https://github.com/fulviofreitas/eero-api/issues/102) [#102](https://github.com/fulviofreitas/eero-api/issues/102)

## [5.0.4](https://github.com/fulviofreitas/eero-api/compare/v5.0.3...v5.0.4) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** use current github-mcp-server v1.6 tool names in triage ([debd404](https://github.com/fulviofreitas/eero-api/commit/debd404cfd8b86abc87c3fe75a22bbfe26fcd907))

## [5.0.3](https://github.com/fulviofreitas/eero-api/compare/v5.0.2...v5.0.3) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** tell issue-triage which MCP server owns which tool ([04bbb3d](https://github.com/fulviofreitas/eero-api/commit/04bbb3dcb5a4c531af0413299408c07da36ab3e2)), closes [#102](https://github.com/fulviofreitas/eero-api/issues/102)

## [5.0.2](https://github.com/fulviofreitas/eero-api/compare/v5.0.1...v5.0.2) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** migrate issue-triage to top-level model, refresh helper docs ([707b354](https://github.com/fulviofreitas/eero-api/commit/707b354cb7257e700c7fcbb7948d778a0063a895))

## [5.0.1](https://github.com/fulviofreitas/eero-api/compare/v5.0.0...v5.0.1) (2026-07-20)

### 🐛 Bug Fixes

* **ci:** recompile issue-triage with gh-aw v0.82.14 to fix squid startup ([d831ba6](https://github.com/fulviofreitas/eero-api/commit/d831ba6a1ce77e5db5547fe46b27c8ab39fd01e2)), closes [#102](https://github.com/fulviofreitas/eero-api/issues/102)

## [5.0.0](https://github.com/fulviofreitas/eero-api/compare/v4.7.0...v5.0.0) (2026-06-11)

### ⚠ BREAKING CHANGES

* **api:** EeroAPI.set_preferred_network() and
EeroAPI.preferred_network_id have been removed (deprecated since 4.7.0).
Use EeroClient.set_preferred_network() / EeroClient.preferred_network_id,
or pass network_id= explicitly to each EeroAPI domain method.

### ♻️ Refactoring

* **api:** remove EeroAPI.set_preferred_network and preferred_network_id ([#66](https://github.com/fulviofreitas/eero-api/issues/66)) ([9ba8a52](https://github.com/fulviofreitas/eero-api/commit/9ba8a5277530e78fc13a21d0ab346ad4d0d59e5b))

## [4.7.0](https://github.com/fulviofreitas/eero-api/compare/v4.6.1...v4.7.0) (2026-06-08)

### ✨ Features

* **api:** deprecate EeroAPI.set_preferred_network and preferred_network_id ([880c2f9](https://github.com/fulviofreitas/eero-api/commit/880c2f996165f41988adc0ea5a8e360f474852a5))

## [4.6.1](https://github.com/fulviofreitas/eero-api/compare/v4.6.0...v4.6.1) (2026-06-05)

### 🐛 Bug Fixes

* **api:** stream response body to avoid truncating large responses ([2a72b64](https://github.com/fulviofreitas/eero-api/commit/2a72b649d2f2efe4f7bf470c65e692a21636f289))

## [4.6.0](https://github.com/fulviofreitas/eero-api/compare/v4.5.0...v4.6.0) (2026-06-05)

### ✨ Features

* **api:** add id_from_url URL/ID extraction helper ([fa16610](https://github.com/fulviofreitas/eero-api/commit/fa16610fcce0d0efcabf7f07acce1f0d4488264b))

## [4.5.0](https://github.com/fulviofreitas/eero-api/compare/v4.4.0...v4.5.0) (2026-06-05)

### ✨ Features

* **auth:** add set_session_token and clear_session_token ([0a8a470](https://github.com/fulviofreitas/eero-api/commit/0a8a470f43d1df4e1b5adc4c10cfe2a26881ba08))
* **exceptions:** add is_auth_error predicate to EeroException ([d912c4e](https://github.com/fulviofreitas/eero-api/commit/d912c4e524c9c017a5897784929d81516c3ee83d))

## [4.4.0](https://github.com/fulviofreitas/eero-api/compare/v4.3.0...v4.4.0) (2026-06-05)

### ✨ Features

* **auth:** try multiple refresh endpoints in order ([a134391](https://github.com/fulviofreitas/eero-api/commit/a134391bffb21b7c450f558c3e6244f779b205a6))
* **base:** auto-refresh on server-driven session-refresh signal ([ce240bd](https://github.com/fulviofreitas/eero-api/commit/ce240bda605fab23e5666b48551256329e3e01f3))
* **base:** refuse 3xx redirects to protect session cookie ([065b8dd](https://github.com/fulviofreitas/eero-api/commit/065b8ddcb48e5f78b38137ceba38091f05c0c964))
* **const:** use mobile-style default User-Agent ([ba548b6](https://github.com/fulviofreitas/eero-api/commit/ba548b652b1dd966f9585f0aeb3e709e5b1b9ce0))

## [4.3.0](https://github.com/fulviofreitas/eero-api/compare/v4.2.0...v4.3.0) (2026-06-05)

### ✨ Features

* **base:** cap response body size at 10 MiB ([2d67cf4](https://github.com/fulviofreitas/eero-api/commit/2d67cf44eb24feb0a652118aed56132f942a0719))

### 📚 Documentation

* **contributing:** explain triage + draft-fix agents to contributors ([d2e72e1](https://github.com/fulviofreitas/eero-api/commit/d2e72e1a5e0392b44b7b878581281285d1497705)), closes [#N](https://github.com/fulviofreitas/eero-api/issues/N)
* deprecate v1.x migration guide ([681ee54](https://github.com/fulviofreitas/eero-api/commit/681ee545849fdac8d490874a242eed7001adc0da))
* **readme:** update ecosystem link from eero-cli to eeroctl ([4ea760a](https://github.com/fulviofreitas/eero-api/commit/4ea760aeb6e0a7eb3b80dfe2d7dd2435bc1f9335))

## [4.2.0](https://github.com/fulviofreitas/eero-api/compare/v4.1.3...v4.2.0) (2026-05-18)

### ✨ Features

* **api:** add data_usage endpoint ([#48](https://github.com/fulviofreitas/eero-api/issues/48)) ([33d38ad](https://github.com/fulviofreitas/eero-api/commit/33d38ad38c77e7e4bbeac719bd9ba222b7fcaf62)), closes [fulviofreitas/eero-prometheus-exporter#54](https://github.com/fulviofreitas/eero-prometheus-exporter/issues/54)

## [4.1.3](https://github.com/fulviofreitas/eero-api/compare/v4.1.2...v4.1.3) (2026-05-12)

### 🐛 Bug Fixes

* **profiles:** invalidate profiles list cache on rename and delete ([#47](https://github.com/fulviofreitas/eero-api/issues/47)) ([5221c12](https://github.com/fulviofreitas/eero-api/commit/5221c12dec2560879962681c933adbaa6350956c))

## [4.1.2](https://github.com/fulviofreitas/eero-api/compare/v4.1.1...v4.1.2) (2026-05-11)

### 🐛 Bug Fixes

* also route set_network_name to /settings endpoint ([bcfdd45](https://github.com/fulviofreitas/eero-api/commit/bcfdd45db0fd5248468f245728917d568366ec27))
* route mutations to /networks/{id}/settings endpoint ([09a0654](https://github.com/fulviofreitas/eero-api/commit/09a0654c7df954ec83daca00126c8cf1e66b21f5)), closes [#43](https://github.com/fulviofreitas/eero-api/issues/43)

## [4.1.1](https://github.com/fulviofreitas/eero-api/compare/v4.1.0...v4.1.1) (2026-05-11)

### 🐛 Bug Fixes

* **ci:** use pull_request_target so auto-merge can access secrets on fork PRs ([346acfb](https://github.com/fulviofreitas/eero-api/commit/346acfbee2b1c0a91f7773b26f6a5ca80f43f122)), closes [#42](https://github.com/fulviofreitas/eero-api/issues/42)

## [4.1.0](https://github.com/fulviofreitas/eero-api/compare/v4.0.7...v4.1.0) (2026-05-11)

### ✨ Features

* **profiles:** add create, rename, and delete profile methods ([702ca29](https://github.com/fulviofreitas/eero-api/commit/702ca294715206c8d4f974569922fd4923c49d00))

## [4.0.7](https://github.com/fulviofreitas/eero-api/compare/v4.0.6...v4.0.7) (2026-04-29)

### 🐛 Bug Fixes

* replace secrets:inherit with explicit secret passthrough ([f344b07](https://github.com/fulviofreitas/eero-api/commit/f344b07e298f8ac7b42a723288f0dfe6b8d2053c)), closes [#41](https://github.com/fulviofreitas/eero-api/issues/41)

### 📚 Documentation

* add DeepWiki badge to README ([a02f6a9](https://github.com/fulviofreitas/eero-api/commit/a02f6a9e014ecc7d7c2f7d5ef8ab1d9d039ca5a6))
* format DeepWiki badge to match shields.io for-the-badge style ([9db1427](https://github.com/fulviofreitas/eero-api/commit/9db1427d41349503b5db545ffd1559f0dbd8c376))

## [4.0.6](https://github.com/fulviofreitas/eero-api/compare/v4.0.5...v4.0.6) (2026-04-21)

### 🐛 Bug Fixes

* **deps:** replace deprecated app-id with client-id in create-github-app-token ([759badd](https://github.com/fulviofreitas/eero-api/commit/759badd559a4c05bac546cb1c1492e0b7b54539c))

## [4.0.5](https://github.com/fulviofreitas/eero-api/compare/v4.0.4...v4.0.5) (2026-04-11)

### 🐛 Bug Fixes

* **ci:** remove eero-ui from notify-downstream matrix ([e08c8cd](https://github.com/fulviofreitas/eero-api/commit/e08c8cdfa0f46e332360bc5258d41f11311f9c0c))

## [4.0.4](https://github.com/fulviofreitas/eero-api/compare/v4.0.3...v4.0.4) (2026-04-10)

### 🐛 Bug Fixes

* remove deprecated prTitle and invalid matchPackageNames from renovate config ([25feab6](https://github.com/fulviofreitas/eero-api/commit/25feab6629ea108f365608b7acfd7a5bb4684038))

## [4.0.3](https://github.com/fulviofreitas/eero-api/compare/v4.0.2...v4.0.3) (2026-04-10)

### 🐛 Bug Fixes

* **ci:** use GitHub App token for semantic-release ([05cc595](https://github.com/fulviofreitas/eero-api/commit/05cc595827a7e2dcc9211b7037e1074fa003f69a))
* resolve credential disclosure warnings in logger calls ([92d9196](https://github.com/fulviofreitas/eero-api/commit/92d91967ebdac89e3a4d8ed37debfe582ad2d6b2))

### ♻️ Refactoring

* point actions to centralized repo fulviofreitas/workflow-arsenal ([f3dd5da](https://github.com/fulviofreitas/eero-api/commit/f3dd5daf7151df4d93d567a0629fe06662590c21))
* point reusable workflows to centralized workflow-arsenal repo ([e31a19c](https://github.com/fulviofreitas/eero-api/commit/e31a19c243e3e96f4b04edc877ae00424473465e))

## [4.0.2](https://github.com/fulviofreitas/eero-api/compare/v4.0.1...v4.0.2) (2026-04-01)

### 🐛 Bug Fixes

* **deps:** consolidate all dependency updates ([#35](https://github.com/fulviofreitas/eero-api/issues/35)) ([a994cc3](https://github.com/fulviofreitas/eero-api/commit/a994cc3563431e9c6fcd0f1fc64fa21eb5a580ba)), closes [#27](https://github.com/fulviofreitas/eero-api/issues/27) [#29](https://github.com/fulviofreitas/eero-api/issues/29) [#30](https://github.com/fulviofreitas/eero-api/issues/30) [#31](https://github.com/fulviofreitas/eero-api/issues/31) [#32](https://github.com/fulviofreitas/eero-api/issues/32) [#33](https://github.com/fulviofreitas/eero-api/issues/33) [#34](https://github.com/fulviofreitas/eero-api/issues/34)

## [4.0.1](https://github.com/fulviofreitas/eero-api/compare/v4.0.0...v4.0.1) (2026-01-24)

### 🐛 Bug Fixes

* **ci:** fix manifest inspect command in docker-build workflow ([d7dbe00](https://github.com/fulviofreitas/eero-api/commit/d7dbe006fee7e789d1359cda70911d5ba00e6ff2))

## [4.0.0](https://github.com/fulviofreitas/eero-api/compare/v3.0.1...v4.0.0) (2026-01-23)

### ⚠ BREAKING CHANGES

* AuthCredentials and AuthAPI no longer manage
preferred_network_id. This is now the responsibility of the CLI.

Changes:
- Remove preferred_network_id from AuthCredentials dataclass
- Remove preferred_network_id property/setter from AuthAPI
- Remove save_preferred_network() and related dirty flag
- Simplify clear_all() method (no preferences to clear)
- EeroAPI and EeroClient now manage preferred_network in-memory only

The cookies.json now only contains auth credentials:
- session_id
- refresh_token
- session_expiry

User preferences (preferred_network_id, use_keyring) should be
managed by the CLI application in its own config.json file.

### ♻️ Refactoring

* remove preferred_network_id from credential storage ([07a1bca](https://github.com/fulviofreitas/eero-api/commit/07a1bca3a71c0e9bdd746055f715300f18539aec))

## [3.0.1](https://github.com/fulviofreitas/eero-api/compare/v3.0.0...v3.0.1) (2026-01-23)

### 🐛 Bug Fixes

* ChainedStorage should save to primary only, not both ([09c156a](https://github.com/fulviofreitas/eero-api/commit/09c156a337e0dc4bb99c2261540c6e925a12d892))

## [3.0.0](https://github.com/fulviofreitas/eero-api/compare/v2.1.4...v3.0.0) (2026-01-23)

### ⚠ BREAKING CHANGES

* Old cookies.json files with user_token are automatically
migrated to use session_id via from_dict() backward compatibility.

### ♻️ Refactoring

* simplify credential storage by removing redundant fields ([eefb832](https://github.com/fulviofreitas/eero-api/commit/eefb832f2d5a24140e8fc79d1265cdfab71d68d7))

## [2.1.4](https://github.com/fulviofreitas/eero-api/compare/v2.1.3...v2.1.4) (2026-01-23)

### 🐛 Bug Fixes

* auth clear now completely removes stored credentials ([4c38602](https://github.com/fulviofreitas/eero-api/commit/4c3860207e5eb7d5caa91e3ec59f35852c8c92e5))

## [2.1.3](https://github.com/fulviofreitas/eero-api/compare/v2.1.2...v2.1.3) (2026-01-23)

### 🐛 Bug Fixes

* prevent tests from polluting OS keychain ([b3cc72d](https://github.com/fulviofreitas/eero-api/commit/b3cc72ddd32c9abdfde0cb5d736f30a1fd043f43))

## [2.1.2](https://github.com/fulviofreitas/eero-api/compare/v2.1.1...v2.1.2) (2026-01-23)

### 🐛 Bug Fixes

* improve auth flow for logout and credential storage ([4d4752c](https://github.com/fulviofreitas/eero-api/commit/4d4752cd60b44917fca51eea0ecfec9580e4d042))

## [2.1.1](https://github.com/fulviofreitas/eero-api/compare/v2.1.0...v2.1.1) (2026-01-23)

### 🐛 Bug Fixes

* handle empty /networks endpoint by falling back to /account ([cfdb520](https://github.com/fulviofreitas/eero-api/commit/cfdb52037076989d11cd21009e29596b00da201e))

## [2.1.0](https://github.com/fulviofreitas/eero-api/compare/v2.0.2...v2.1.0) (2026-01-23)

### ✨ Features

* **ci:** add reusable actions for renovate workflow standardization ([a073135](https://github.com/fulviofreitas/eero-api/commit/a0731352be5128a17721421357481603850e1107))

## [2.0.2](https://github.com/fulviofreitas/eero-api/compare/v2.0.1...v2.0.2) (2026-01-22)

### 🐛 Bug Fixes

* use GitHub App token for downstream notifications ([0b6d7c9](https://github.com/fulviofreitas/eero-api/commit/0b6d7c945408156f5d9e506bef6ab8759fa58f4a))

## [2.0.1](https://github.com/fulviofreitas/eero-api/compare/v2.0.0...v2.0.1) (2026-01-22)

### 🐛 Bug Fixes

* trigger patch release ([808c2b1](https://github.com/fulviofreitas/eero-api/commit/808c2b1fcccb0953f27e113ca0ee5cccaad2f42f))

## [2.0.0](https://github.com/fulviofreitas/eero-api/compare/v1.4.3...v2.0.0) (2026-01-22)

### ⚠ BREAKING CHANGES

* raw response architecture (v2.0.0)

### ✨ Features

* raw response architecture (v2.0.0) ([2df19c8](https://github.com/fulviofreitas/eero-api/commit/2df19c823032b5ddc555530c39a2dad14d49ad26))

### 📚 Documentation

* add important notes about unofficial status and Amazon login limitation ([def3a40](https://github.com/fulviofreitas/eero-api/commit/def3a40b3ad7bd655ff364c9e5d368cf0baef437))

## [2.0.0](https://github.com/fulviofreitas/eero-api/compare/v1.4.3...v2.0.0) (2026-01-22)

### ⚠️ BREAKING CHANGES

This is a major breaking release that fundamentally changes how the library returns data.

* **All API methods now return raw JSON responses** from the Eero Cloud API without any transformation
* **Pydantic models removed** - The `models/` directory has been deleted; downstream clients must handle their own data transformation
* **No data extraction** - Response envelopes (`{"meta": {...}, "data": {...}}`) are returned as-is
* **No field renaming** - Raw field names like `wan_ip` are preserved (previously renamed to `public_ip`)
* **No status normalization** - Status values returned exactly as received from API

### 🔄 Migration Required

All downstream clients must update their code to:
1. Extract data from the `{"meta": {...}, "data": {...}}` envelope
2. Handle raw field names (e.g., `wan_ip` instead of `public_ip`)
3. Implement their own data transformation/normalization

See [MIGRATION.md](MIGRATION.md) for detailed upgrade instructions.

### ✨ Features

* **raw responses:** all endpoints return unmodified Eero Cloud API responses
* **passthrough architecture:** library now focuses on HTTP transport and authentication only

### 🗑️ Removed

* `src/eero/models/` - All Pydantic models (Network, Device, Eero, Profile, Account, Activity, Diagnostics)
* Data extraction logic from all API methods
* Field renaming/mapping in all API methods
* Status normalization (EeroNetworkStatus, EeroDeviceStatus enums removed from exports)
* Fallback data creation on errors

### 📚 Documentation

* Added MIGRATION.md with comprehensive upgrade guide
* Updated README.md with raw response examples

## [1.4.3](https://github.com/fulviofreitas/eero-api/compare/v1.4.2...v1.4.3) (2026-01-21)

### 🐛 Bug Fixes

* **api:** handle all HTTP 2xx status codes as success responses ([7b57787](https://github.com/fulviofreitas/eero-api/commit/7b57787db973dcdd63c30ee089464a9c866f26f3))

## [1.4.2](https://github.com/fulviofreitas/eero-api/compare/v1.4.1...v1.4.2) (2026-01-20)

### 🐛 Bug Fixes

* **ci:** use PR title only for squash merge to pass commitlint ([6b4747f](https://github.com/fulviofreitas/eero-api/commit/6b4747fc419131baa4930c1d181f6c0eecb07e71))

## [1.4.1](https://github.com/fulviofreitas/eero-api/compare/v1.4.0...v1.4.1) (2026-01-20)

### 🐛 Bug Fixes

* **security:** resolve credential disclosure in logs and add SecureLogger ([40f46a0](https://github.com/fulviofreitas/eero-api/commit/40f46a08cb6211518917e608d0c16cb5febca948))

## [1.4.0](https://github.com/fulviofreitas/eero-api/compare/v1.3.1...v1.4.0) (2026-01-20)

### ✨ Features

* add device pause and profile device management APIs ([023733c](https://github.com/fulviofreitas/eero-api/commit/023733c2a161ff9ff491c69836914c38e3e349ca))

## [1.3.1](https://github.com/fulviofreitas/eero-api/compare/v1.3.0...v1.3.1) (2026-01-19)

### 🐛 Bug Fixes

* detect actual version change in semantic-release action ([5d2f1ab](https://github.com/fulviofreitas/eero-api/commit/5d2f1ab6b5dc68c684ab0ed3e19d08d897122db9))

### 📚 Documentation

* add uv installation method to README ([0b11d85](https://github.com/fulviofreitas/eero-api/commit/0b11d85085e8edfcbf533ee68a9a0f509e3c8021))

## [1.3.0](https://github.com/fulviofreitas/eero-api/compare/v1.2.6...v1.3.0) (2026-01-19)

### ✨ Features

* release v1.3.0 ([c8f760b](https://github.com/fulviofreitas/eero-api/commit/c8f760bdc46cdf676c0eaede98ca613c8356684d))

### 🐛 Bug Fixes

* **ci:** remove invalid workflows permission from auto-merge ([d0cc06a](https://github.com/fulviofreitas/eero-api/commit/d0cc06adf5601d5a3343f6c96a7fbe45daeeb9b5))

## [1.2.6](https://github.com/fulviofreitas/eero-api/compare/v1.2.5...v1.2.6) (2026-01-18)

### 🐛 Bug Fixes

* **ci:** use GitHub App for auto-merge to support workflow file changes ([96f7ed1](https://github.com/fulviofreitas/eero-api/commit/96f7ed1035104665fb78293c6dadf52980d9165a))

## [1.2.5](https://github.com/fulviofreitas/eero-api/compare/v1.2.4...v1.2.5) (2026-01-18)

### 🐛 Bug Fixes

* **ci:** add robust conditions to prevent publish on failed release ([dd9b482](https://github.com/fulviofreitas/eero-api/commit/dd9b482ccf3bf64a756d70c40e4a1970deab962d))

### 📚 Documentation

* update documentation with PyPI publishing information ([1ff0694](https://github.com/fulviofreitas/eero-api/commit/1ff06941c451bc6a9d9b758065dfb6b5953dfd90))

## [1.2.4](https://github.com/fulviofreitas/eero-api/compare/v1.2.3...v1.2.4) (2026-01-18)

### 🐛 Bug Fixes

* **ci:** inline pypi-publish steps to avoid composite action Docker issue ([a9d8eb2](https://github.com/fulviofreitas/eero-api/commit/a9d8eb20e43e91bafb86a8aa34c785f6ba86a9bb))

## [1.2.3](https://github.com/fulviofreitas/eero-api/compare/v1.2.2...v1.2.3) (2026-01-18)

### 🐛 Bug Fixes

* **ci:** run notify-downstream in parallel with publishing ([9d0e5cc](https://github.com/fulviofreitas/eero-api/commit/9d0e5cc64dfabdc2e86ab28b3cc3c2f5542de330))

## [1.2.2](https://github.com/fulviofreitas/eero-api/compare/v1.2.1...v1.2.2) (2026-01-18)

### 🐛 Bug Fixes

* **ci:** disable attestations and fix repository-url handling ([67e1c0c](https://github.com/fulviofreitas/eero-api/commit/67e1c0cd8c0e8154359696e702fd114bb9ba9f15))

## [1.2.1](https://github.com/fulviofreitas/eero-api/compare/v1.2.0...v1.2.1) (2026-01-18)

### 🐛 Bug Fixes

* **ci:** append dev0 suffix for TestPyPI versions ([752e77e](https://github.com/fulviofreitas/eero-api/commit/752e77ea77ec36446a9f7fdfe628ce528b62a17a))

## [1.2.0](https://github.com/fulviofreitas/eero-api/compare/v1.1.0...v1.2.0) (2026-01-18)

### ✨ Features

* **ci:** chain TestPyPI validation before PyPI publish ([2bb5b5b](https://github.com/fulviofreitas/eero-api/commit/2bb5b5b5173c80ffeb3d8a1b1eee2f3ac8b9a22b))

### ♻️ Refactoring

* **ci:** use matrix strategy for downstream notifications ([8b55db6](https://github.com/fulviofreitas/eero-api/commit/8b55db6abd88b79526b57fa221ac5150e2c9c621))

## [1.1.0](https://github.com/fulviofreitas/eero-api/compare/v1.0.0...v1.1.0) (2026-01-18)

### ✨ Features

* **ci:** add PyPI publishing with Trusted Publishing ([15504b7](https://github.com/fulviofreitas/eero-api/commit/15504b783c79fd98f7e24b917656313190635245))

## 1.0.0 (2026-01-18)

### ✨ Features

* initial release of eero-api ([4854f74](https://github.com/fulviofreitas/eero-api/commit/4854f74c9340f9174a47d151665bbef149378e8a))
