# Docs lookup — fetching Langfuse documentation

Public documentation needs no Langfuse credentials, instance selection, or connectivity probe. For SDK questions, identify the installed/locked version from the consumer repository first; do not query the latest package release unless the user requested latest or an upgrade target.

Use adequate version-matched source/types/docs already supplied for an unchanged API. Fetch requested docs or missing evidence for new, changed, or uncertain behavior. Record the version, symbol, and source used; current docs alone do not prove compatibility with an older pin.

If the page URL is already known, fetch it directly with Method 2b. Otherwise discover it with 2a, then use 2c only if the index misses it.

## Method 2a — llms.txt index

The canonical machine-readable index of all Langfuse documentation is at:

```text
https://langfuse.com/llms.txt
```

Fetch the index when the relevant page path is unknown:

```text
WebFetch https://langfuse.com/llms.txt
```

The index lists slugs and titles. Use it to identify the correct page path before fetching. Do not guess paths from training-data memory — page locations change across Langfuse versions.

## Method 2b — Fetch a page as markdown

Append `.md` to any Langfuse documentation path to retrieve it as clean markdown:

```text
WebFetch https://langfuse.com/docs/<path>.md
```

Alternatively, pass `Accept: text/markdown` as a header in a curl call if the `.md` suffix does not work for a given path:

```bash
curl -s -H "Accept: text/markdown" "https://langfuse.com/docs/<path>"
```

Prefer `WebFetch` over `curl` — it handles redirects and encoding automatically.

**Responses can be large.** Extract only the section relevant to the operator's question. Do not emit the entire page into the conversation.

## Method 2c — Search API fallback

When the exact page path is unknown after consulting llms.txt, use the Langfuse search API:

```text
WebFetch https://langfuse.com/api/search-docs?query=<url-encoded-terms>
```

Example for searching SDK tracing configuration:

```text
WebFetch https://langfuse.com/api/search-docs?query=sdk+tracing+configuration
```

Returns a JSON array of matching pages with titles and paths. Pick the most relevant result and fetch its content via Method 2b.

## Preferred order

1. Use a known, relevant URL directly; otherwise fetch `llms.txt` to find the page.
2. Fetch the page via the `.md` suffix (or markdown header).
3. If the page is not in the index, use the search API (2c), then fetch (2b).
4. Check the guidance against the target SDK version; use versioned source/docs when current docs differ. Do not silently upgrade the consumer to match the page.

## NEVER implement from changelog posts

Changelog entries (paths under `/changelog/`) confirm that a feature exists and when it shipped. They do NOT provide complete, current implementation guidance — code examples in changelogs are illustrative and may reference pre-release APIs.

Always implement from:
- The docs page (e.g. `/docs/sdk/…`) retrieved via 2b.
- The API reference (e.g. `/docs/api`) retrieved via 2b.

Use changelogs only to confirm a feature exists at a minimum version before checking the SDK docs for the authoritative usage pattern.
