---
title: Use these docs with AI agents
description: Give an AI coding assistant the eero-api documentation as plain text through llms.txt and its companion files, and a prompt with the rules that keep generated code correct and safe for your network.
---

Give an AI coding assistant the eero-api documentation in a form it can read, plus a short set of rules, so that the code it writes calls real methods and doesn't restart your network by accident.

This site publishes the documentation as plain-text files that follow the [llms.txt convention](https://llmstxt.org/). Large language models (LLMs) and the agents built on them read these files more reliably than HTML pages. The files are generated from the same pages that you're reading, so they describe the same release: eero-api 8.5.3.

## The files

| File | Contents | Use it when |
|---|---|---|
| [`/llms.txt`](/llms.txt) | A short index: what eero-api is, three key rules, and links to the other files. It doesn't contain the pages. | An agent supports llms.txt discovery, or you want it to choose which file to load. |
| [`/llms-full.txt`](/llms-full.txt) | Every page on the site, in full. | The agent has a large context window, or you need complete detail, such as every parameter of every method. |
| [`/llms-small.txt`](/llms-small.txt) | Every page, shortened. | The context window is limited, but the agent needs the whole site. |
| [`/_llms-txt/guides.txt`](/_llms-txt/guides.txt) | Getting started, installation, configuration, and the task guides, shortened. | The agent writes a script or an integration and needs patterns more than signatures. |
| [`/_llms-txt/api-reference.txt`](/_llms-txt/api-reference.txt) | Every reference page, shortened: classes, methods, exceptions, and helpers, with exact signatures. | The agent needs to check a method name, a parameter, or an exception class. |

The full URL of each file starts with `https://eero-api-docs.pages.dev`, for example `https://eero-api-docs.pages.dev/llms-full.txt`.

### What the shortened files leave out

`llms-small.txt` and the two files under `/_llms-txt/` are shortened in the same way:

- Note and tip asides are removed. Caution and danger asides, including every warning about writes that restart the mesh, are kept.
- Collapsible `<details>` sections are removed.
- Whitespace in prose is collapsed. Code blocks are kept unchanged.

In every file, each page starts with its title as a heading and its one-line description. `llms-full.txt` and `llms-small.txt` list the home page, the getting-started pages, and the installation page first, and the project pages, such as this one, last. The FAQ and the troubleshooting page appear only in `llms-full.txt` and `llms-small.txt`.

## Choose a file

- **Writing a new script:** load `/_llms-txt/guides.txt`, and add `/_llms-txt/api-reference.txt` if the agent invents method names or parameters.
- **Reviewing or debugging existing code:** load `/_llms-txt/api-reference.txt`; it has every signature and every exception.
- **Upgrading from an older release:** load `llms-full.txt` or `llms-small.txt`. Only these two files contain the [migration guide](/project/migration/) and [Deprecations and removals](/project/deprecations/).
- **Not sure:** load `llms-small.txt` if it fits in the agent's context. If it doesn't, load the custom file that matches the task.

## Give an agent the documentation

1. Choose a file from the table.
2. Give the agent the file. Depending on the tool, do one of the following:
   - Paste the file's URL and ask the agent to read it.
   - Download the file and add it to the project or the conversation as context.
   - Add the URL to the tool's list of documentation sources, if the tool has one.
3. Add the rules in [Prompt snippet](#prompt-snippet) to your prompt or to your project's instructions for the agent.
4. Review the generated code before you run it, especially any call that changes a setting.

## Prompt snippet

Copy the following rules into your prompt, or into the instructions file that your agent reads for every request:

```text
You are writing Python code that uses eero-api 8.5.3 (PyPI package "eero-api", import name "eero").
Documentation: https://eero-api-docs.pages.dev/llms-full.txt

Rules:
1. The SDK is async only. Every network call is a coroutine: await it inside an async function,
   and run the program with asyncio.run(main()). There is no synchronous API.
2. Open the client with `async with EeroClient() as client:` so that the HTTP session closes.
   Use EeroAPI only when EeroClient lacks something.
3. Every method returns the raw JSON envelope {"meta": ..., "data": ...} as a dict.
   Read results from response.get("data"), read every field with .get(), and never use
   attribute access on a result. data can be an object or a list, depending on the method.
4. Only call methods and parameters that exist in the documentation. On EeroClient, network_id
   is an optional trailing argument; on EeroAPI domain methods, it is the required first argument.
5. Never retry a write in a loop or automatically. Retry only reads.
6. DNS, DHCP, and MLO mode writes restart every eero on the network, and other settings writes
   might too.
   Before any settings write, read the current value, compare it with the desired value,
   and write only when they differ. Write once.
7. An HTTP 200 response means the API accepted a write, not that it applied it.
   Verify every write by reading the value back.
8. Catch specific exceptions from `eero`, such as EeroAuthenticationException and
   EeroRateLimitException. EeroValidationException and EeroRateLimitException are not
   subclasses of EeroAPIException.
9. Use placeholders in examples: YOUR-NETWORK-ID, you@example.com, MAC 00:00:5e:00:53:01,
   IP addresses 192.0.2.x and 2001:db8::.
```

Rules 5 through 7 matter most. Code that an agent writes in a retry loop or on a schedule, without a read before the write, can restart your network again and again. For the reasoning and a complete example, see [Network settings](/guides/network-settings/#the-safe-write-pattern).

## Keep the agent on the right version

The files always describe the latest release on this site. If your project pins an older eero-api version, tell the agent which version you use, and ask it to check the [migration guide](/project/migration/) for differences. To confirm your installed version, run `pip show eero-api`.

## Related

- [Reference overview](/reference/overview/): the public names and the conventions that every method follows.
- [`EeroClient` reference](/reference/eero-client/): the constructor, cache, and network resolution.
- [Raw response format](/reference/raw-responses/): the envelope that rule 3 describes.
- [Error handling](/guides/error-handling/): which exceptions to catch, and how to retry reads.
