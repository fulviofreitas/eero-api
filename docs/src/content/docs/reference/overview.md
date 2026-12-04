---
title: API reference overview
description: How the eero-api reference is organised, the public surface exported from the eero package, return-type and async conventions, and the stability and deprecation policy.
---

This section documents every public name in `eero-api` 8.5.3. The signatures were taken from the installed package, and the behaviour described was checked against the source.

## How the reference is organised

| Page | What it covers |
|---|---|
| [EeroClient](/reference/eero-client/) | The high-level client: constructor, lifecycle, properties, cache, network targeting, and an index of its method groups |
| EeroClient methods (sidebar group) | One page per method group, for example [`/reference/client/networks/`](/reference/client/networks/). Each method has its own heading, so the anchor is the method name: `/reference/client/networks/#get_networks` |
| [EeroAPI](/reference/eero-api/) | The low-level aggregator: constructor, its own members, the 38 domain attributes, and the transport methods every domain inherits |
| Domain APIs (sidebar group) | One page per domain class, for example [`/reference/domains/dns-policies/`](/reference/domains/dns-policies/). The page slug is the `EeroAPI` attribute name with `_` replaced by `-` |
| [Exceptions](/reference/exceptions/) | The 12 exception classes, their attributes, and how HTTP responses map onto them |
| [Error catalogue](/reference/errors/) | `ErrorGroup`, `classify_error_code` and `exception_for_error` |
| [Utilities](/reference/utilities/) | URL and ID helpers, the secure-logging helpers, and the user-relevant constants in `eero.const` |

For task-oriented explanations, see the guides, for example [Error handling](/guides/error-handling/) and [Low-level EeroAPI](/guides/low-level-api/).

## The public surface: `eero.__all__`

The package root exports exactly these 26 names:

```python
from eero import EeroClient, EeroAPI, EeroException  # and so on
```

| Name | Kind | Summary | Reference |
|---|---|---|---|
| `EeroClient` | class | High-level client with an in-memory cache and preferred-network resolution | [EeroClient](/reference/eero-client/) |
| `EeroAPI` | class | Low-level aggregator over 38 domain APIs. `network_id` is required on every network-scoped call | [EeroAPI](/reference/eero-api/) |
| `EeroException` | exception | Base class of every SDK exception | [Exceptions](/reference/exceptions/#eeroexception) |
| `EeroAuthenticationException` | exception | Authentication failure (every HTTP 401) | [Exceptions](/reference/exceptions/#eeroauthenticationexception) |
| `EeroRateLimitException` | exception | Rate limited: HTTP 429, or `error.rate.limit` on any status | [Exceptions](/reference/exceptions/#eeroratelimitexception) |
| `EeroNetworkException` | exception | Transport failure (`aiohttp.ClientError`) | [Exceptions](/reference/exceptions/#eeronetworkexception) |
| `EeroTimeoutException` | exception | The request timed out | [Exceptions](/reference/exceptions/#eerotimeoutexception) |
| `EeroValidationException` | exception | Client-side validation failure, or an API 400 carrying a validation error string | [Exceptions](/reference/exceptions/#eerovalidationexception) |
| `EeroAPIException` | exception | Any other API error, invalid response or blocked redirect | [Exceptions](/reference/exceptions/#eeroapiexception) |
| `EeroAccessDeniedException` | exception | HTTP 403 with `error.access.denied` | [Exceptions](/reference/exceptions/#eeroaccessdeniedexception) |
| `EeroClientBlockedException` | exception | The API rejects this client version | [Exceptions](/reference/exceptions/#eeroclientblockedexception) |
| `EeroNotFoundException` | exception | HTTP 404 | [Exceptions](/reference/exceptions/#eeronotfoundexception) |
| `EeroPremiumRequiredException` | exception | The feature needs an Eero Plus subscription | [Exceptions](/reference/exceptions/#eeropremiumrequiredexception) |
| `EeroFeatureUnavailableException` | exception | The feature is unavailable on this device or network | [Exceptions](/reference/exceptions/#eerofeatureunavailableexception) |
| `ErrorGroup` | enum (`str, Enum`) | The 11 groups of the API's error-string catalogue | [Error catalogue](/reference/errors/#errorgroup) |
| `classify_error_code` | function | Map a `meta.error` string to its `ErrorGroup` | [Error catalogue](/reference/errors/#classify_error_code) |
| `exception_for_error` | function | Build, without raising, the exception the SDK raises for an error response | [Error catalogue](/reference/errors/#exception_for_error) |
| `id_from_url` | function | Return the trailing ID of an API URL, or a bare ID unchanged | [Utilities](/reference/utilities/#id_from_url) |
| `join_api_path` | function | Join a host-relative API path onto the API host | [Utilities](/reference/utilities/#join_api_path) |
| `resolve_link` | function | Resolve a named link from an envelope's `resources` object | [Utilities](/reference/utilities/#resolve_link) |
| `resource_url` | function | Turn a bare ID, a path or an absolute URL into a validated absolute URL | [Utilities](/reference/utilities/#resource_url) |
| `self_url` | function | Resolve an envelope's own `url` link | [Utilities](/reference/utilities/#self_url) |
| `sub_resource_url` | function | Resolve a sub-resource URL, preferring the parent's published link | [Utilities](/reference/utilities/#sub_resource_url) |
| `get_secure_logger` | function | Return a `SecureLoggerAdapter` that redacts sensitive fields | [Utilities](/reference/utilities/#get_secure_logger) |
| `SecureLoggerAdapter` | class | A `logging.LoggerAdapter` that redacts log arguments and `extra` | [Utilities](/reference/utilities/#secureloggeradapter) |
| `redact_sensitive` | function | Return a redacted copy of a value, for safe logging | [Utilities](/reference/utilities/#redact_sensitive) |

The package also defines `eero.__version__` (`"8.5.3"`). It is not listed in `__all__`.

## Importable, but outside `__all__`

You can import these modules and names, but the package root does not re-export them:

| Module or name | Contents |
|---|---|
| `eero.const` | Constants such as `DEFAULT_USER_AGENT`, `LEGACY_USER_AGENT`, `API_HOST` and `MAX_RESPONSE_BYTES`. See [Utilities: `eero.const`](/reference/utilities/#eeroconst) |
| `eero.api.auth_storage` | The credential storage backends (`KeyringStorage`, `FileStorage`, `ChainedStorage`, `MemoryStorage`) and `create_storage()`. You cannot inject them through the `EeroClient` or `EeroAPI` constructors: the backend is always chosen from `use_keyring` and `cookie_file`. See [Session persistence](/configuration/session-persistence/) |
| `eero.logging.add_sensitive_pattern`, `eero.logging.DEFAULT_SENSITIVE_PATTERNS` | Helpers for extending the redaction pattern set. See [Utilities](/reference/utilities/#add_sensitive_pattern) |
| `eero.errors.*_ERRORS`, `eero.errors.message_for_error_code` | The member strings of each catalogue group, as `FrozenSet[str]`, and the message builder. See [Error catalogue](/reference/errors/) |
| `eero.api.links.validate_identifier`, `child_url`, `rewrite_version`, `require_family_path` | Lower-level URL helpers that the domain modules use |
| `eero.api.base.BaseAPI`, `AuthenticatedAPI`, `RequestEncoding` | The transport base classes and the request body-encoding marker |
| The domain classes (`eero.api.networks.NetworksAPI` and the others) | Reach them as attributes of an `EeroAPI` instance. See [EeroAPI](/reference/eero-api/#domain-attributes) |

## Stability

- **Public:** the 26 names in `eero.__all__`, plus the methods and attributes these pages document on `EeroClient`, `EeroAPI` and the domain objects they expose.
- **Private:** any name that starts with an underscore. This includes `EeroClient._api`, the `EeroAPI` instance that an `EeroClient` wraps, which is not covered by semver. To call a domain method that has no `EeroClient` wrapper, create an [`EeroAPI`](/reference/eero-api/) yourself.
- **Outside `__all__`:** the modules in the table above can be imported, and some of them are described on these pages, but they are not re-exported from the package root. If you depend on them, pin your version.

## Conventions

### Async only

Every network operation is a coroutine. You need an event loop, and you must use the client as an async context manager (`async with`) or call `close()` yourself. Neither `EeroClient` nor `EeroAPI` supports `with` (they define no `__enter__`), and the SDK has no synchronous wrapper.

A few members are synchronous:

- the properties `is_authenticated`, `credentials_persisted` and (on `EeroClient` only) `preferred_network_id`. Do not `await` them.
- `EeroClient.clear_cache()` and `EeroClient.set_preferred_network()`.

```python
import asyncio
from eero import EeroClient

async def main() -> None:
    async with EeroClient() as client:
        if not client.is_authenticated:          # property, no await
            await client.login("you@example.com")
            await client.verify(input("Code: "))
        networks = await client.get_networks()
        print(networks["meta"])

asyncio.run(main())
```

### Return type: the raw envelope

API methods return `Dict[str, Any]`: the API's JSON response object, parsed but not otherwise changed. The usual shape is:

```python
{"meta": {"code": 200, ...}, "data": ...}   # "data" may be an object or a list
```

- A `204` response or an empty body returns `{}`.
- A 2xx body that is not valid UTF-8, is not valid JSON, or is valid JSON but not an object raises `EeroAPIException`.
- The SDK has no model classes, and there is no `eero.models` module. Pull fields out of `data` yourself.
- Methods that return something other than an envelope say so in their signature. For example, `login()` and `verify()` return `bool`, and `EeroClient.clear_profile_schedule()` returns `List[Dict[str, Any]]`.
- `EeroClient.get_networks()` is the one method that can return a merged result rather than a single response. See [EeroClient: raw responses](/reference/eero-client/#raw-responses).

### Network targeting

On `EeroAPI` and the domain objects, `network_id` is a **required** argument of every network-scoped method. On `EeroClient` it is an optional argument: when you leave it out, the client uses the [preferred network](/reference/eero-client/#network-id-resolution).

## Versioning and deprecations

- Releases follow semantic versioning, and breaking changes ship only in major versions. The SDK tracks an undocumented cloud API, so pin your version (for example `eero-api==8.5.3`) and read the changelog before you move to a new major.
- When a symbol is deprecated, it keeps working and emits a `DeprecationWarning` that names the release that will remove it.
- In 8.5.3 there is exactly one deprecated item. The `reporter_data` parameter of `EeroAPI.burst_reporters.create_burst_reporter()` emits *"deprecated and will be removed in 9.0.0; the API operation takes no body."* Call the method without it. `EeroClient.create_burst_reporter()` does not have this parameter.
- Not every removal had a deprecation window first. For example:
  - `EeroAPI.set_preferred_network` and `EeroAPI.preferred_network_id` were deprecated in 4.7.0 and removed in 5.0.0.
  - `eero.models` was removed in 2.0.0.
  - Version 8.0.0 removed a set of methods that had never worked against the live API, without deprecating them first.

  If an import or attribute lookup fails after an upgrade, check the changelog.
