# Otoverse

An interactive, browser-based 3D educational atlas of otology. The first milestone is the
**Cochlea Explorer**, a research-informed, procedurally generated human cochlea you can orbit,
dissect layer by layer and annotate.

**Live:** https://trussel.ch/otoverse/

> For education and visualization only. The geometry is simplified and partly illustrative
> (see [docs/science/cochlea-model.md](docs/science/cochlea-model.md)). Do not use it for
> clinical decisions. Independent private project, not affiliated with any institution or vendor.

![Cochlea Explorer: scala tympani selected](docs/images/cochlea-explorer.jpg)

## Features (prototype)

- Procedural cochlea (2.6 turns, spiral fitted to measured lateral-wall lengths) with scala vestibuli, scala media,
  scala tympani, basilar membrane, osseous spiral lamina, helicotrema, modiolus, round window,
  otic capsule, spiral ligament, stria vascularis, spiral limbus, spiral ganglion, cochlear
  nerve, organ of Corti and tectorial membrane
- Orbit / pan / zoom with smooth transitions; views: Overview, Apical, Basal, Profile, Round
  window, Section close-up
- Select from the model, labels or list; per-structure visibility, opacity, isolate, focus
- Information panel with clinical notes, geometry status (research-informed / illustrative)
  and references
- Tonotopy overlay (Greenwood 1990) with hover read-out of characteristic frequency
- Cochlear implant electrode arrays, lateral-wall or perimodiolar: generic, illustrative devices in
  their final position, with the angular insertion depth and place frequency of every contact
- Mid-modiolar section: clips the model through the modiolar axis to show all three scalae,
  with tissue textures on the cut faces
- Meshopt-compressed model (about 3.94 MB gzipped), checked against a 10 MB budget in CI
- Right or left ear: a switch mirrors the model, and links keep the side
- Phones: below 768 px the panels collapse into a bottom sheet
- Keyboard: `Esc` deselect · `R` reset view · `L` labels · `T` tonotopy · `S` section

![Section close-up: the cochlear duct with the organ of Corti and tectorial membrane](docs/images/section-close-up.jpg)

## Getting started

Requirements: Node 22 (`.nvmrc`), and Python ≥ 3.12 with numpy if you regenerate assets.

```sh
npm ci
npm run dev           # http://localhost:5173
```

| Command                             | Purpose                                                                                          |
| ----------------------------------- | ------------------------------------------------------------------------------------------------ |
| `npm run check`                     | typecheck, lint, format check, unit tests, asset tests                                           |
| `npm test`                          | Vitest unit/component tests                                                                      |
| `npm run test:e2e`                  | Playwright end-to-end (desktop, tablet and mobile). First run: `npx playwright install chromium` |
| `npm run assets`                    | regenerate the models in `public/models` and their manifests                                     |
| `npm run build` / `npm run preview` | production build and local preview                                                               |
| `npm run format`                    | Prettier                                                                                         |

## Deployment (GitHub Pages)

`.github/workflows/deploy.yml` builds on every push to `main` and publishes to GitHub Pages under
`/<repo>/`. The site is live at **https://trussel.ch/otoverse/**: the account's Pages custom
domain, to which `dtrussel.github.io/otoverse/` redirects.

One-time setup:

- **Settings → Pages → Source: GitHub Actions**
- **Settings → Environments → github-pages → Deployment branches:** allow `main`. GitHub
  creates this rule for whichever branch was the default when Pages was enabled.

To build for another sub-path locally: `BASE_PATH=/otoverse/ npm run build`.

## Repository structure

```
src/domain   pure logic        src/content  text, references, views, manifest
src/scene    3D (R3F)          src/ui       panels and controls       src/app  composition
tools/assets Python generators → public/models (GLB) + src/content/generated (manifest)
e2e          Playwright        docs         architecture, science, ADRs, roadmap
```

## Documentation

- [Architecture](docs/architecture.md) · [ADRs](docs/adr) · [Glossary](GLOSSARY.md)
- [Cochlea model: assumptions and limitations](docs/science/cochlea-model.md)
- [References and provenance](docs/science/references.md)
- [Asset pipeline](docs/asset-pipeline.md) · [Roadmap](docs/roadmap.md) · [Backlog](docs/backlog.md)
- AI-assisted development: [AGENTS.md](AGENTS.md), [agent skills](docs/agents/skills.md)

## Tech stack

TypeScript (strict) · React 19 · three.js via React Three Fiber and Drei · Vite · Tailwind CSS 4 ·
Vitest · Playwright · Python + numpy for assets · GitHub Actions.
