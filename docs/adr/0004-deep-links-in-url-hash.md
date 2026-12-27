# ADR-0004: Deep links as a versioned, diff-from-defaults URL hash

- Status: accepted (2026-12-18)

## Context

Users want to share or bookmark an explorer setup (spec #14). The site is static on GitHub
Pages under a base path (ADR-0001), so there is no server to rewrite paths, and query strings
would mix with the deployment URL. Shared links get pasted into slides, chats and handouts,
where they are truncated or hand-edited.

## Decision

Encode the shareable state in `location.hash` as URL-search-params-style text:

```
#v=1&view=apical&sel=basilar-membrane&hide=scala-vestibuli&op=scala-media:0.15&labels=0&tono=1&sec=1
```

- `v` comes first. A missing or unknown version reads as an empty link.
- Only values that differ from the defaults are written, so the default state has no hash.
  Opacity is rounded to two decimals.
- The link carries the named view, selection, per-structure visibility and opacity, labels,
  tonotopy and the mid-modiolar section (`sec=1`, added later without a version bump: old
  links simply lack it). It leaves out hover, focus requests, the frequency probe and the free camera pose.
- A link describes the whole shareable state: anything it does not mention takes its default
  value. Ids are percent-encoded, so `&`, `,`, `:` and `=` remain separators.
- Parsing never throws. Unknown keys, ids, views and malformed values are ignored. A selected
  structure is always visible.
- Encoding lives in `src/domain/deepLink.ts` (pure, generic over ids). The reducer's
  `restoreLink` action replaces the shareable state. `src/app/useDeepLinkSync.ts` writes the
  hash with `history.replaceState` and restores on `hashchange`. The write runs after every state change, not only when the hash changes, so a
  broken link that restores to the defaults is still cleared from the address bar.

## Consequences

- Links work on any static host and base path. The address bar is always shareable, and the
  Back button is not filled with scene edits.
- Changing a structure's default display changes what old links show for structures they do
  not mention. Removing an id silently drops it from old links. Bump `v` if a change would
  make old links misleading.
- The camera pose is not exact: links restore a named view, so they look the same on every
  screen size.
- Future scenes and features (e.g. the clipping plane, #7) add their own keys. The ear side
  (`side=left`, #5, ADR-0006) was added like this, and so was the electrode array
  (`array=lateral-wall-array`, #42). While its details are open, `sel` holds the array's id; `sel`
  with an array that the link does not show is ignored. `contact=5` (#43) selects a contact of that
  array by its number and is read only beside such a `sel`; a number the array does not have is
  ignored.
