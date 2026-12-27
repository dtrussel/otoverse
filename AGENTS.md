# AGENTS.md: Otoverse

Otoverse is a static, client-side 3D educational atlas of otology (ear anatomy, cochlear
implants, instruments, procedures). The first milestone is the **Cochlea Explorer**.
Education and visualization only: never present illustrative geometry as validated anatomy.

## Commands

```sh
npm ci                 # install (Node 22)
npm run dev            # dev server, http://localhost:5173
npm run check          # typecheck + lint + format check + unit tests + asset tests
npm run test:e2e       # Playwright (desktop, tablet, mobile); builds and previews the app
npm run assets         # regenerate public/models/cochlea.glb + manifest (Python 3.12+, numpy, Node + npm ci)
npm run build          # production build in dist/
npm run perf:payload   # initial JS budget, on the build in dist/
npm run perf:lighthouse # first-paint budget, on the build in dist/ (needs Chrome or CHROME_PATH)
```

Run `npm run check` before every commit. Run `npm run test:e2e` when touching the scene or UI.

## Layout and boundaries

```
tools/assets/   Python generators → public/models/*.glb + src/content/generated/*.json
tools/perf/     performance budget checks run in CI
src/domain/     pure TypeScript logic (no React, no three.js): state reducer, Greenwood…
src/content/    educational text, references, camera views, typed manifest access
src/scene/      React Three Fiber components (rendering only)
src/ui/         HTML panels and controls
src/app/        composition, context, keyboard shortcuts
docs/           architecture, science, ADRs, roadmap, agent config
```

- `domain/` must not import from `scene/`, `ui/` or `app/`. `content/` must not import React.
- Structure ids are the contract between geometry and content: a mesh named `scala-tympani`
  in the GLB ↔ `COCHLEA_STRUCTURES['scala-tympani']`. `src/content/content.test.ts` enforces it.
- Never edit `public/models/*.glb` or `src/content/generated/*` by hand: change the generator,
  run `npm run assets`, commit both. A test fails if the committed asset is stale.

## Conventions

- TypeScript strict, `noUncheckedIndexedAccess`; no non-null assertions outside tests.
- Scene units are **millimetres**; +Y is the modiolar axis (base → apex). See
  `docs/architecture.md#coordinates`.
- Keep dependencies minimal; ask before adding a runtime dependency.
- Prefer data-driven additions (new structure = generator mesh + content entry) over new code paths.
- Tests: Vitest for `domain/`, `content/`, UI panels; `unittest` for generators; Playwright for
  user flows. Write the failing test first for logic (`/tdd`).
- Accessibility: every control is a real button/input with an accessible name; keyboard works.

## Scientific accuracy (non-negotiable)

- Every generator parameter is tagged `sourced`, `qualitative` or `illustrative` with a note.
- Cite only references you have verified; record how in `docs/science/references.md`.
  Never invent measurements, DOIs or PMIDs. If a value can't be verified, mark it illustrative.
- Each structure declares `geometry.status` (`research-informed` | `illustrative`), shown in the UI.
- Document simplifications in `docs/science/cochlea-model.md`.

## When to use which skill

See `docs/agents/skills.md` for the full table. Skills marked (user) can only be started by the
user, so suggest them by name; call the others yourself. In short:

- New feature, unclear scope → `/grill-with-docs` (user), then `/to-spec` (user) and
  `/to-tickets` (user).
- Implementing a ticket → `/implement` (user), with `/tdd` for logic.
- Something broken or slow → `/diagnosing-bugs`.
- Before opening a PR → `/code-review`, then `/pr`.
- Anatomical or technical facts needed → `/research` (primary sources only).
- Module shape feels wrong → `/codebase-design` or `/improve-codebase-architecture` (user).

Keep the process proportionate: small fixes don't need specs or tickets.

## Agent skills

### Issue tracker

GitHub Issues on `dtrussel/otoverse`, via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
