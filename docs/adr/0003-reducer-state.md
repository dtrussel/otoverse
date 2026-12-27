# ADR-0003: One pure reducer for explorer state; camera moves as requests

- Status: accepted (2026-12-18)

## Decision

Explorer state (selection, hover, per-structure visibility and opacity, overlays) lives in a
framework-free reducer (`src/domain/viewerState.ts`), provided through React context. No state
library is added. Camera transitions are dispatched as requests with a nonce and executed by an
R3F component.

## Consequences

- Loading an electrode array (#42) follows the pattern of the camera requests: the state says
  that its file is wanted, a hook in the scene fetches it and dispatches the outcome.
- Logic is unit-tested without WebGL. Future scenes reuse the reducer by passing their own ids.
- Every context consumer re-renders on each change. That is fine at this scale. Revisit (selector
  hooks or `zustand`, already a transitive dependency of R3F) if profiling shows a problem.
