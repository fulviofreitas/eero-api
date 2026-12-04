---
title: API reference overview
description: The 26 public names that eero-api 8.5.3 exports, where each one is documented, and the conventions every method follows for async calls, return values, network targeting, and versioning.
---

The `eero` package exports 26 public names. For most tasks, use [`EeroClient`](/reference/eero-client/). Use [`EeroAPI`](/reference/eero-api/) when you want every call to reach the API and you pass `network_id` yourself.

These pages document `eero-api` 8.5.3. The signatures match the installed package, and the described behavior matches the source.

## Reference pages

- [EeroClient](/reference/eero-client/): the high-level client. Covers the constructor, lifecycle, properties, cache, network ID resolution, and an index of method groups.
- **EeroClient methods** (sidebar group): one page per method group, such as [Networks](/reference/client/networks/). Each method is a heading, so its anchor is the method name, for example `/reference/client/networks/#get_networks`.
- [EeroAPI](/reference/eero-api/): the low-level aggregator. Covers the constructor, its own members, the 38 domain attributes, and the transport methods that every domain object inherits.
- **Domain APIs** (sidebar group): one page per domain class, such as [`DnsPoliciesAPI`](/reference/domains/dns-policies/). The page slug is the `EeroAPI` attribute name with `_` replaced by `-`.
- [Raw response format](/reference/raw-responses/): the JSON envelope that every method returns.
- [Exceptions](/reference/exceptions/): the 12 exception classes, their attributes, and how HTTP responses map to them.
- [Error catalog](/reference/errors/): `ErrorGroup`, `classify_error_code()`, and `exception_for_error()`.
- [Utilities](/reference/utilities/): URL and ID helpers, secure-logging helpers, and the constants in `eero.const`.

For task-oriented explanations, see the guides, such as [Error handling](/guides/error-handling/) and [Low-level EeroAPI](/guides/low-level-api/).

## Public names

The package root exports exactly these 26 names in `eero.__all__`:

| Name | Kind | Summary | Reference |
|---|---|---|---|
| `EeroClient` | class | High-level client with an in-memory cache and a preferred network. | [EeroClient](/reference/eero-client/) |
| `EeroAPI` | class | Low-level aggregator over 38 domain APIs. Every network-scoped call requires `network_id`. | [EeroAPI](/reference/eero-api/) |
| `EeroException` | exception | Base class of every SDK exception. | [`EeroException`](/reference/exceptions/#eeroexception) |
| `EeroAuthenticationException` | exception | Authentication failure, including every HTTP 401. | [`EeroAuthenticationException`](/reference/exceptions/#eeroauthenticationexception) |
| `EeroRateLimitException` | exception | Rate limit: HTTP 429, or `error.rate.limit` on any status except 401. | [`EeroRateLimitException`](/reference/exceptions/#eeroratelimitexception) |
| `EeroNetworkException` | exception | Transport failure (`aiohttp.ClientError`). | [`EeroNetworkException`](/reference/exceptions/#eeronetworkexception) |
| `EeroTimeoutException` | exception | The request timed out. | [`EeroTimeoutException`](/reference/exceptions/#eerotimeoutexception) |
| `EeroValidationException` | exception | The SDK rejected an argument, or the API returned a 400 with a validation error string. | [`EeroValidationException`](/reference/exceptions/#eerovalidationexception) |
| `EeroAPIException` | exception | Any other API error, an invalid response, or a blocked redirect. | [`EeroAPIException`](/reference/exceptions/#eeroapiexception) |
| `EeroAccessDeniedException` | exception | HTTP 403 with `error.access.denied`. | [`EeroAccessDeniedException`](/reference/exceptions/#eeroaccessdeniedexception) |
| `EeroClientBlockedException` | exception | The API rejects this client version. | [`EeroClientBlockedException`](/reference/exceptions/#eeroclientblockedexception) |
| `EeroNotFoundException` | exception | HTTP 404. | [`EeroNotFoundException`](/reference/exceptions/#eeronotfoundexception) |
| `EeroPremiumRequiredException` | exception | The feature needs an Eero Plus subscription. | [`EeroPremiumRequiredException`](/reference/exceptions/#eeropremiumrequiredexception) |
| `EeroFeatureUnavailableException` | exception | The feature is unavailable on this eero or network. | [`EeroFeatureUnavailableException`](/reference/exceptions/#eerofeatureunavailableexception) |
| `ErrorGroup` | enum (`str, Enum`) | The 11 groups of the API's error-string catalog. | [`ErrorGroup`](/reference/errors/#errorgroup) |
| `classify_error_code` | function | Maps a `meta.error` string to its `ErrorGroup`. | [`classify_error_code()`](/reference/errors/#classify_error_code) |
| `exception_for_error` | function | Builds, without raising, the exception that the SDK raises for an error response. | [`exception_for_error()`](/reference/errors/#exception_for_error) |
| `id_from_url` | function | Returns the trailing ID of an API URL, or a bare ID unchanged. | [`id_from_url()`](/reference/utilities/#id_from_url) |
| `join_api_path` | function | Joins a host-relative API path onto the API host. | [`join_api_path()`](/reference/utilities/#join_api_path) |
| `resolve_link` | function | Resolves a named link from an envelope's `resources` object. | [`resolve_link()`](/reference/utilities/#resolve_link) |
| `resource_url` | function | Turns a bare ID, a path, or an absolute URL into a validated absolute URL. | [`resource_url()`](/reference/utilities/#resource_url) |
| `self_url` | function | Resolves an envelope's own `url` link. | [`self_url()`](/reference/utilities/#self_url) |
| `sub_resource_url` | function | Resolves a sub-resource URL, and prefers the parent's published link. | [`sub_resource_url()`](/reference/utilities/#sub_resource_url) |
| `get_secure_logger` | function | Returns a `SecureLoggerAdapter` that redacts sensitive fields. | [`get_secure_logger()`](/reference/utilities/#get_secure_logger) |
| `SecureLoggerAdapter` | class | A `logging.LoggerAdapter` that redacts log arguments and `extra`. | [`SecureLoggerAdapter`](/reference/utilities/#secureloggeradapter) |
| `redact_sensitive` | function | Returns a redacted copy of a value for safe logging. | [`redact_sensitive()`](/reference/utilities/#redact_sensitive) |

The package also defines `eero.__version__`, which is `"8.5.3"`. It is not in `__all__`.

```python
from eero import EeroClient, EeroException, __version__
```

## Importable names outside `__all__`

You can import the following modules and names, but the package root doesn't re-export them:

- **`eero.const`**: constants such as `DEFAULT_USER_AGENT`, `LEGACY_USER_AGENT`, `API_HOST`, and `MAX_RESPONSE_BYTES`. See [`eero.const`](/reference/utilities/#eeroconst).
- **`eero.api.auth_storage`**: the credential storage backends (`KeyringStorage`, `FileStorage`, `ChainedStorage`, and `MemoryStorage`) and `create_storage()`. You can't pass a backend to the `EeroClient` or `EeroAPI` constructor. The SDK always chooses the backend from `use_keyring` and `cookie_file`. See [Session persistence](/configuration/session-persistence/).
- **`eero.logging.add_sensitive_pattern`** and **`eero.logging.DEFAULT_SENSITIVE_PATTERNS`**: helpers that extend the redaction pattern set. See [`add_sensitive_pattern()`](/reference/utilities/#add_sensitive_pattern).
- **`eero.errors.*_ERRORS`** and **`eero.errors.message_for_error_code`**: the member strings of each catalog group as `FrozenSet[str]`, and the message builder. See [Error catalog](/reference/errors/).
- **`eero.api.links.validate_identifier`**, **`child_url`**, **`rewrite_version`**, and **`require_family_path`**: lower-level URL helpers that the domain modules use.
- **`eero.api.base.BaseAPI`**, **`AuthenticatedAPI`**, and **`RequestEncoding`**: the transport base classes and the request body-encoding marker.
- **The domain classes**, such as `eero.api.networks.NetworksAPI`: reach them as attributes of an `EeroAPI` instance. See [Domain attributes](/reference/eero-api/#domain-attributes).

## Stability

- **Public**: the 26 names in `eero.__all__`, and the methods and attributes that these pages document on `EeroClient`, `EeroAPI`, and the domain objects they expose. Semantic versioning covers them.
- **Private**: any name that starts with an underscore. This includes `EeroClient._api`, the `EeroAPI` instance that an `EeroClient` wraps. To call a domain method that has no `EeroClient` wrapper, create an `EeroAPI` instance yourself.
- **Outside `__all__`**: the modules in the previous section. Some are documented on these pages, but the package root doesn't re-export them. If you depend on them, pin your version.

## Conventions

### Every network operation is a coroutine

Every method that sends a request is a coroutine, so you need an event loop. Use the client as an async context manager (`async with`), or call `__aenter__()` and `close()` yourself. Neither `EeroClient` nor `EeroAPI` supports a plain `with` statement, because neither defines `__enter__`. The SDK has no synchronous wrapper.

A few members are synchronous. Don't `await` them:

- The properties `is_authenticated` and `credentials_persisted` <span class="api-tag api-tag--property" title="Property">property</span>, and on `EeroClient` only, `preferred_network_id` <span class="api-tag api-tag--property" title="Property">property</span>.
- `EeroClient.clear_cache()` and `EeroClient.set_preferred_network()` <span class="api-tag api-tag--sync" title="Synchronous: call without await">sync</span>.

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

### Methods return the raw envelope

API methods return `Dict[str, Any]`: the API's JSON response object, parsed but otherwise unchanged. The usual shape is `{"meta": {"code": 200, ...}, "data": ...}`, where `data` is an object or a list. The SDK has no model classes and no `eero.models` module, so you read fields from `data` yourself.

- A `204` response or an empty body returns `{}`.
- A 2xx body that isn't valid UTF-8, isn't valid JSON, or is valid JSON but not an object raises `EeroAPIException`.
- A method that returns something other than an envelope says so in its signature. For example, `login()` and `verify()` return `bool`, and `EeroClient.clear_profile_schedule()` returns `List[Dict[str, Any]]`.
- `EeroClient.get_networks()` is the only method that can merge several responses into one result. See [`get_networks()` results](/reference/eero-client/#raw-responses).

For the envelope's fields and how to read them, see [Raw response format](/reference/raw-responses/).

### Network targeting

- **`EeroAPI` and domain objects**: every network-scoped method requires `network_id`, usually as its first argument.
- **`EeroClient`**: `network_id` is an optional trailing argument. When you omit it, the client uses the preferred network. See [Network ID resolution](/reference/eero-client/#network-id-resolution).

On `EeroClient`, always pass `network_id` by keyword. In a method that takes other arguments, a positional ID binds to the first parameter instead, and not every method detects the mistake.

## Versioning and deprecations

- Releases follow semantic versioning, and breaking changes ship only in major versions. The SDK tracks an undocumented cloud API, so pin your version (for example, `eero-api==8.5.3`) and read the changelog before you upgrade to a new major version.
- A deprecated symbol keeps working and emits a `DeprecationWarning` that names the release that removes it.
- Version 8.5.3 has exactly one deprecated item <span class="api-tag api-tag--deprecated" title="Deprecated: emits DeprecationWarning">deprecated</span>: the `reporter_data` parameter of [`EeroAPI.burst_reporters.create_burst_reporter()`](/reference/domains/burst-reporters/#create_burst_reporter). Passing it emits `The reporter_data parameter of create_burst_reporter is deprecated and will be removed in 9.0.0; the API operation takes no body.` Call the method without it. `EeroClient.create_burst_reporter()` doesn't have this parameter.
- Past removals, not all of which had a deprecation period first:
  - `EeroAPI.set_preferred_network` and `EeroAPI.preferred_network_id` were deprecated in 4.7.0 and removed in 5.0.0.
  - `eero.models` was removed in 2.0.0.
  - Version 8.0.0 removed, without prior deprecation, a set of methods that had never worked against the live API.

If an import or attribute lookup fails after an upgrade, check the changelog, [Deprecations and removals](/project/deprecations/), and the [Migration guide](/project/migration/).
