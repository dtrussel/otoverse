# Architecture

Otoverse is a static single-page application. There is no backend: everything (code, models,
content) ships as files that GitHub Pages can serve.

```
                 offline (Python)                         runtime (browser)
 ┌────────────────────────────────────┐     ┌───────────────────────────────────────────┐
 │ tools/assets/generate_cochlea.py   │     │ src/content   text, refs, views, manifests│
 │ tools/assets/generate_arrays.py    │     │ src/domain    pure logic (reducer, …)     │
 │  + cochlea/ package (params, canal,│──┬─▶│ src/scene     R3F: model, labels, camera  │
 │  core, capsule, array…)            │  │  │ src/ui        panels, controls            │
 │  → parametric meshes               │  │  │ src/app       composition + state         │
 └────────────────────────────────────┘  │  └───────────────────────────────────────────┘
   public/models/cochlea.glb ◀──────────┤
   public/models/*-array.glb ◀──────────┤
   src/content/generated/*-manifest.json◀┘
```

## Layers

| Layer          | Knows about                                                  | Must not know about      |
| -------------- | ------------------------------------------------------------ | ------------------------ |
| `tools/assets` | anatomy parameters, glTF                                     | the web app              |
| `domain`       | plain data                                                   | React, three.js, content |
| `content`      | structure ids, generated manifest                            | React, three.js          |
| `scene`        | three.js / R3F, content, state, the `SceneProps` it is given | panels, breakpoints      |
| `ui`           | content, state                                               | three.js                 |
| `app`          | everything (composition root)                                |                          |

**Why offline generation?** (ADR-0001) Geometry is produced by a reproducible Python script and
committed as GLB. The app treats it like any other asset, so a future segmented µCT-derived
mesh can replace the procedural one without code changes, as long as mesh names stay the same.
The manifest carries what the app needs beyond geometry: label anchors, bounds, model
parameters with provenance, and derived metrics.

**State** (ADR-0003) is one `useReducer` (`src/domain/viewerState.ts`) provided through React
context. It is generic over structure ids so future scenes (middle ear, implant) can reuse it.
Camera moves are expressed as _requests_ (`viewRequest`, `focusRequest` with a nonce) and
executed by `scene/CameraRig.tsx`, which keeps imperative camera code out of the reducer.

**Deep links** (ADR-0004): the shareable part of the state (named view, selection, display,
overlays, electrode array) is mirrored into the URL hash by `app/useDeepLinkSync.ts`, using the pure codec in
`domain/deepLink.ts`. The initial state is decoded from the hash, so a linked view is the
first frame; later hash changes dispatch `restoreLink`.

## Data flow for a structure

1. Generator emits a mesh named `<id>` and a manifest entry `{ id, anchor, bounds }`.
2. `content/cochleaStructures.ts` holds everything known about `<id>` as content: text, colour,
   tissue, geometry status, references, default visibility/opacity, and the facts the scene
   reads from it: `tissue` (material), `cutPattern` (histological texture of its cut face,
   `content/cutPatterns.ts`), `cutFaceAs` (another structure whose cut face it continues),
   `solidCutFace`, `micro` (labelled only close up) and `tonotopic` (carries the frequency map).
3. `scene/parts.ts` finds meshes by name and assigns materials; `scene/CochleaModel.tsx` applies
   display state and routes pointer events to the reducer.
4. `scene/StructureLabels.tsx` places an HTML label at the manifest anchor.

Adding a structure, every step (the compiler or a test catches each one you miss, except the
last two):

1. Generator: a profile or builder, an entry in `build()`, an anchor and a section anchor
   (`tools/assets/cochlea/`, see [asset-pipeline.md](./asset-pipeline.md#generator-layout)), a
   colour in `STRUCTURE_COLORS` (the fallback material for third-party viewers) and the id in
   the generator test's `EXPECTED`.
2. Content: the id in `COCHLEA_STRUCTURE_IDS` and an entry in `COCHLEA_STRUCTURES`, with its
   `cutPattern` and any of the optional facts above.
3. Scene: its draw order in `RENDER_ORDER` (`scene/parts.ts`).
4. If it encloses other structures (like the otic capsule), add it to `ENCLOSING` in the same
   file, so it draws front faces only.
5. If it is cut by the section, add it to `SECTIONED` in the generator, so it gets a label on
   the cut face.

Then `npm run assets && npm run check`. `content.test.ts` fails if mesh names and content ids
drift apart.

## Electrode arrays

An array (spec: [electrode-arrays](./specs/electrode-arrays.md)) is shown in addition to the
structures, one at a time. It is not a structure: it has an asset and a manifest of its own and no
Display.

- **Registry.** `content/arrays.ts` lists the arrays there are (`ARRAY_IDS`) and what is said of
  them (`ARRAYS`); `arrayManifest(id)` gives anchors, contacts and parameters. The Implant choice,
  the scene and the deep links follow it, so the interface offers exactly what is listed.
- **Contacts.** The array's details list every contact (`ui/ContactTable.tsx`) with its angle and
  its place frequency (`content/contacts.ts`: the app's one Greenwood function, at the contact's
  fraction of the basilar membrane). What holds for every array is said there; which angles are
  measured is said by each array itself (`angles` in its content). `contact` and `hoveredContact`
  in the state are numbers, 1 being the deepest, and mean something only beside the array in
  `selected` and `hovered`: selecting anything else clears the contact. The scene draws a contact
  singled out in amber, with its values beside it (`scene/ContactTags.tsx`); one that the section
  cut away keeps its tag, marked as such.
- **State.** `array` is the one shown, `arrayLoad` how its file is doing (`loading`, `ready`,
  `failed`). `selected` and `hovered` hold a structure's id or the array's (`PartId`), so details,
  emphasis, outline and bottom sheet treat both alike. `chooseArray` also caps the opacity of
  what covers the scala tympani (`arrayAction` in `app/explorerStore.ts`). The scala and the
  spiral ligament go below 20 %, so the section leaves them open and shows the array running on
  inside; the scala vestibuli and media stay at 20 % and keep their cut faces. The osseous spiral
  lamina, the limbus and the stria vascularis go down to 50 %, the most an array shows through. Every
  array gets the same, so the view does not depend on which one was chosen before.
- **Loading.** `useArrayLoader` (`scene/modelScenes.ts`, called in `Viewer`) fetches the file when
  the state says `loading`, and dispatches `arrayLoad` with the outcome. It neither suspends nor
  throws, so the cochlea stays whatever happens. The panel (`ui/ImplantChoice.tsx`) reports a
  failure and tries again by setting `loading`; on a phone the sheet turns to it. If the whole scene
  cannot be shown (`sceneFailed`), only the scene's own message says so.
- **Parts.** The scene draws `Part`s (`scene/parts.ts`): one mesh per structure, and for an array
  its body, its wires and each contact, all with the array's id. The body is see-through by itself
  (`Part.opacity`) and drawn after what is inside it. Clipping, caps, cut-face picking, shadows
  and mirroring run over the parts, so they need no code of their own for arrays. A contact's part
  has its number, found by its mesh's name (`meshName` in the manifest).
- **Drawing.** Up to eight layers of faint shells lie over an array seen from the apex and would
  veil it almost entirely. It is therefore drawn after them (`ARRAY_RENDER_ORDER`), as if they were
  clear, while opaque structures still hide it. So do the dense translucent ones (above 50 %): `scene/ArrayMask.tsx` draws their depth once more right before the array.
  The structures themselves look the same with and without an array. A contact singled out shows
  faintly through whatever hides it (`scene/HiddenContact.tsx`), unless the section cut it away.
- **Picking.** A contact is picked through its array's clear silicone. An array is thin and lies inside shells, so it is picked through those up to 50 %
  opacity (`scene/visibleHit.ts`), which can otherwise be picked themselves.

Adding an array: the generator (`tools/assets/cochlea/array.py`), its manifest in `content/manifests/` and `content/manifest.ts`, its id and an entry in
`content/arrays.ts`, and `npm run assets && npm run check`.

## Coordinates

All geometry uses the **Otoverse Cochlear Frame (OCF)**, modelled on the consensus cochlear
coordinate system (Verbist et al. 2010: z-axis through the modiolus, angular depth from the
round window):

- units: **millimetres** (1 scene unit = 1 mm)
- +z (OCF) / **+Y (glTF, three.js)**: modiolar axis, base → apex
- origin: on the modiolar axis at the height of the basal-turn canal centre (our choice; the
  consensus paper defines its own origin)
- angle 0 / +X: the centre of the round window; angles increase counter-clockwise seen from
  the apex, and the basal hook lies at negative angles
- glTF export maps OCF (x, y, z) → (x, z, −y): a proper rotation, no mirroring

**Ear side.** The model is a right ear (`science/research/ear-side.md`). The app mirrors it at
runtime across the plane through the axis and the round window (glTF z → −z) for the left one
(ADR-0006). Future scenes (temporal bone, middle ear) will need a head-level frame and a
documented transform into OCF (see roadmap).

## Narrow layout

Below 48rem (768 px, more with a larger default font; `ui/useIsNarrow.ts`, Tailwind's `max-md`)
`app/layouts.tsx` swaps the side panels
for a **bottom sheet** (`ui/BottomSheet.tsx`). Its bar has one button per panel, _Structures_ and
_About_ (the selected structure's name once there is one), and opens one at a time to half the
height below the header. The view bar and the disclaimer sit right above the sheet, open or
closed; the view bar scrolls sideways.

- **Which panel is open** is pure logic (`domain/bottomSheet.ts`). Selecting in the scene, or
  opening a deep link with a selection, opens the details; clearing the selection closes them;
  the structure list stays open while structures are chosen in it. Selecting the selected
  structure again reopens its details. It is local UI state, not part
  of the deep link.
- **Framing.** `app` decides the layout and tells the scene (`scene/sceneProps.ts`: `layout` and
  `insets`), so the breakpoint is not repeated there. `scene/framing.ts` holds how far back the
  camera stands: side panels limit the width beside them, a phone's aspect ratio limits it
  otherwise. When that changes (a resized or rotated window) `CameraRig` scales the current
  distance alike, keeping the direction and the target. Focus on a structure also moves back for
  the height the controls leave, and there looks at the structure's middle. `ui/ClearArea.tsx` measures what
  the controls cover above and below, and `CameraRig` shifts the picture (a camera view offset,
  so the orbit target and the canvas size do not change) to centre the model in between.
  `SceneStage` places the loading text and the error card in the same area.
- Known limitation: labels keep their size, so on a phone they overlap more than on a desktop
  (a neighbour can cover one entirely) and some run past the right edge. Zooming in spreads
  them, and every structure is also in the list.

## Rendering

- `@react-three/drei` `CameraControls` for orbit/pan/zoom and animated view transitions.
- Procedural `Environment` built from `Lightformer`s (no HDR download, works offline), a warm
  shadow-casting key light, a cool rim light and `ContactShadows`. Lights and model stay put
  while the camera moves, so neither shadow is drawn every frame: the key light's shadow map is
  redrawn when the parts, their Display or the section change (`CochleaModel`), the ground
  shadow when the structures drawn, the array or the section change (`GroundShadow` in `Viewer`).
- **Materials** come from each structure's `tissue` (`bone`, `fluid`, `membrane`,
  `soft-tissue`, and `silicone` and `metal` for arrays; `scene/structureLook.ts`): a physically based response per tissue, and a
  colour tinted toward the tissue while keeping the key colour's hue. Selected and hovered
  structures show the key colour at full strength, with a faint emissive glow in the same colour.
- **Post-processing** (`scene/Effects.tsx`, a lazily loaded chunk): ambient occlusion (N8AO),
  an outline in the key colour around the selected structure (none while the section is shown:
  the outline pass ignores clipping planes), depth of field focused on the orbit target, ACES
  tone mapping and SMAA. The composer's output is opaque, so it draws the page's gradient as the scene
  background. It is skipped under `prefers-reduced-motion` and dropped for the session when the
  frame budget (`scene/frameBudget.ts`) sees a median below 40 fps during continuous rendering
  (frames the previous frame requested, however far apart; idle gaps of on-demand rendering do
  not count).
  The outline shows through whatever is in front of the structure. The outline pass can tell
  hidden edges from visible ones, but its depth test takes every mesh for opaque, see-through
  shells and the plane of the ground shadow included, so both get the same colour. The effects
  wait for the model and take the meshes of the ear shown from it (`scene/modelScenes.ts`), so
  a structure selected by a link is outlined however late the model loads, and stays outlined when
  the ear is switched.
- **Software rendering** (SwiftShader, llvmpipe, Microsoft Basic Render Driver: the browser's
  fallback on blocklisted GPUs and in VMs, and CI): no post-processing and no multisampling from
  the start. This plainer look is a decision, not a stopgap: devices that render in software
  keep it. Ambient occlusion and MSAA were the largest parts of a frame after the model itself.
  A frame there still takes seconds at 1440 × 900 (CI's SwiftShader, 2 cores), and
  Chromium keeps drawing commands coming faster than that: without pacing, a camera flight
  queued a dozen frames, and everything waiting on the GPU (the frame on screen, a screenshot,
  the next page) waited for the whole queue. So while the composer is off, `PacedFrames`
  (`Viewer`) draws a frame only once the GPU has finished the last one (`scene/framePacer.ts`,
  a WebGL fence); a flight then draws fewer frames, each where the camera is by then.
- Translucent shells (`scala-*`) use `depthWrite = false` and a fixed `renderOrder`
  (inner opaque structures first). Only opaque meshes receive shadows to avoid acne.
- Shells below 20 % opacity and hidden structures let the pointer through, so inner structures
  stay selectable.
- Tonotopy colours are vertex colours computed once at load from `uv.x` (relative position
  along the partition from the base, written by the generator).
- **Mid-modiolar section**: structure materials clip with one plane from the manifest
  (`section`, `content/section.ts`; needs `gl.localClippingEnabled`). `scene/SectionCaps.tsx`
  draws the cut faces solid with the stencil-capping technique (needs a stencil buffer and
  closed, consistently wound meshes, which the generator tests). Each cap is a quad of the
  plane only as large as its structure's bounds (`scene/capGeometry.ts`): the stencil trims it
  anyway, but every pixel of it is shaded, which a software renderer pays for in full. Raycasting ignores clipping,
  so `CochleaModel` skips hits on the clipped side and picks a cut face by the same parity test
  the caps use (`scene/sectionPick.ts`). Shells below 20 % opacity get no cap, like picking,
  except structures whose content asks for a `solidCutFace` (the otic capsule): their cut face
  is drawn and pickable at any opacity, as bone reads in a histological slice. Labels move to
  the generated section anchors.
- **Micro-structure labels**: the organ of Corti and the tectorial membrane (`micro` in their
  content) are too small to label legibly at the scale of the whole cochlea. Their labels show
  only in the close-up views (`CLOSE_UP_VIEWS` in `domain/views.ts`, the Section close-up) and
  while they are selected or hovered.
- **Tonotopy** colours every structure whose content sets `tonotopic` (the basilar membrane and
  the organ of Corti); the frequency probe reads the same structures. The generator gives both
  the fraction of the membrane's length as `uv.x` (`sweep(…, uv_span=…)`), tested within 0.1 %.

## Accessibility

Target: WCAG 2.1 AA. `e2e/a11y.spec.ts` runs axe (`@axe-core/playwright`, WCAG 2.1 A/AA and
best-practice rules) on the main flows: first load, a selected structure, each camera view,
tonotopy and section, a deep link. It fails on any violation and on anything axe leaves for
review, except colour contrast:

- **Contrast over the scene.** Panels and labels are translucent over the WebGL canvas, whose
  pixels axe cannot read, so it can only flag their contrast for review. The same spec therefore
  hides the canvas, paints the backdrop white (the worst a bright cut face could be) and has axe
  check every panel against that. Hence the panels are `ink-900/90`, the title and disclaimer
  plates `ink-950/80`, `ink-400` is `#949eb2`, and accent-coloured text uses `accent-text`.
  The 3D labels overlap one another, so axe cannot place them even then; their plates are
  `ink-950/80`, computed to keep ≥ 4.5:1 over white (white/90 text ≈ 8.9:1, the dimmed
  `ink-300` ≈ 5.0:1). Labels other than the selection recede by their dot, never by fading.
- **The 3D view** is a `region` landmark ("Interactive 3D model of the cochlea") described by
  `ViewDescription`: a visually hidden polite live region with the current view's `narration`
  (`content/views.ts`), so choosing a view, Reset or the Section switch is announced. Narrations
  are qualitative, like the model. The canvas itself has no accessible content; every structure
  in it is also reachable as a real button (its label, and the structures panel).
- **The bottom sheet** (narrow layout) is not modal, so it never traps focus: its bar buttons are
  disclosures (`aria-expanded`, `aria-controls`) that keep the focus when they open a panel, with
  the panel next in the tab order. `Esc` or the button closes it; focus that was inside goes back
  to the panel's button. `e2e/mobile.spec.ts` covers this and audits each open panel.
- **Reduced motion** (`prefers-reduced-motion: reduce`): the camera jumps to views and to a
  focused structure instead of flying (`scene/motionPolicy.ts`), the post-processing effects are
  off (`effectsPolicy`) and CSS transitions finish at once (`index.css`). An E2E test follows a
  label frame by frame to check the jump. The user's own orbit keeps its light damping: it
  follows the pointer rather than moving on its own.

## Dependencies

Runtime: React, three.js, `@react-three/fiber`, `@react-three/drei`,
`@react-three/postprocessing` and its peer `postprocessing` (the effect passes it wraps; it must
be installed alongside it). The GLB is decoded with three's own `MeshoptDecoder`. Development
only: `meshoptimizer` (the asset post-step, ADR-0005), Vite, TypeScript, Vitest, Playwright,
`@axe-core/playwright`, `@lhci/cli` (Lighthouse in CI),
ESLint and Prettier. Ask before adding a runtime dependency (AGENTS.md).

## Performance budget

Spec #17: GLB ≤ 10 MB gzipped, 60 fps on a recent iPad and on a laptop with an integrated GPU,
first render ≤ 3 s on broadband.

| Measure                     | Value (2026-12-24)                     | How                                     |
| --------------------------- | -------------------------------------- | --------------------------------------- |
| `cochlea.glb`               | 6.09 MB raw, 3.94 MB gzipped (meshopt) | `test_compress_glb.py`, enforced in CI  |
| `lateral-wall-array.glb`    | 0.83 MB raw, 0.54 MB gzipped (meshopt) | fetched when chosen (`implant.spec.ts`) |
| `perimodiolar-array.glb`    | 0.47 MB raw, 0.27 MB gzipped (meshopt) | fetched when chosen                     |
| Before compression          | 12.26 MB raw, 6.32 MB gzipped          | generator output (manifest `asset`)     |
| Initial JS                  | 0.311 MB raw, 0.098 MB gzipped         | `npm run perf:payload`, enforced in CI  |
| Before code-splitting       | 1.456 MB raw, 0.404 MB gzipped         | same script on the earlier build        |
| Scene chunk (lazy)          | 1.126 MB raw, 0.300 MB gzipped         | `npm run build`                         |
| Effects chunk (lazy)        | 0.400 MB raw, 0.188 MB gzipped         | `npm run build`                         |
| Shell first paint, slow 4G  | 1.85 s (3.51 s before code-splitting)  | Lighthouse, enforced in CI, see below   |
| Frame rate, target hardware | **pending**: not measured yet          | manual, see below                       |
| First render on broadband   | **pending**: not measured yet          | manual, see below                       |

Sizes are decimal megabytes (10⁶ bytes), gzip level 9. The GLB was measured at generator version
0.15.2, the initial JavaScript and the scene chunk on 2026-12-27, the effects chunk and
the first paint on 2026-12-24.

**Code splitting.** `App` loads `scene/Viewer` (three.js, R3F, drei and everything in `scene/`
that uses them) with a dynamic import, so the page and its panels show, and work, before the 3D
code arrives. `app/SceneStage.tsx` stands in for it: a `status` message until the model is in the
scene, and an `alert` with a reload button if the code, the model or WebGL fails, while the panels
keep working. Nothing in `ui/`, `content/`, `domain/` or `app/` may import three.js, directly or
through a scene module (the tonotopy colours are therefore in `content/tonotopyScale.ts`).

**Manifests.** The generated manifests hold a note on the provenance of every parameter, which the
app never shows. `content/manifests/` re-exports only the keys it uses, so the bundler drops the
rest (about 9.7 kB gzipped); the tests read the full files (`src/test/manifests.ts`).

**Gates in CI** (dev dependency: `@lhci/cli`, which runs Lighthouse several times and asserts on
the median):

- **Initial JS ≤ 110 kB gzipped** (`npm run perf:payload` after a build; 98.1 kB measured, 11 %
  headroom). `tools/perf/initial_payload.mjs` counts the scripts `index.html` loads or preloads
  and everything they import statically. A static import of three.js anywhere in the shell, or a
  preload of the scene chunk, breaks it.
- **First and Largest Contentful Paint ≤ 2.5 s** (`npm run perf:lighthouse`, `lighthouserc.json`),
  median of 5 runs on Lighthouse's slow 4G profile (1.85 s measured in the agent container, 35 %
  headroom for slower CI runners; the build before code-splitting takes 3.51 s and fails). Both
  are paints of the page shell, **not** of the model. The throttling is applied (`devtools`), not
  simulated: Lighthouse's default simulation gave the same first paint (about 0.78 s) with and
  without code-splitting, so it could not catch a regression. The CPU is not slowed, which would
  add the runner's own noise.
- **Left out:** the performance score, Total Blocking Time, Time to Interactive and Speed Index.
  They include the scene's first frames, which CI draws in software WebGL, so they measure
  SwiftShader and the runner (Total Blocking Time varied twofold between five local runs).

**Pending:** the frame-rate and first-render targets of spec #17 (#23, #26) are not verified.
They can only be measured on real devices; CI and the agent containers
render with SwiftShader (software WebGL), whose timings say nothing about a GPU. To measure:
open the production build (`npm run build && npm run preview -- --host`) on the device, orbit
continuously for 10 s in Overview and in Section close-up, and read the frame rate from the
browser's performance tools (Safari Web Inspector on iPad, Chrome DevTools "Frame rendering
stats" on a laptop). For first render, load with the cache disabled and the network throttled
to a broadband profile and note the time to the first frame of the model. Record the device,
browser and result in this table.

## Testing

| What                        | Tool                                                        | Where                    |
| --------------------------- | ----------------------------------------------------------- | ------------------------ |
| Generator geometry and GLB  | Python `unittest`                                           | `tools/assets/test_*.py` |
| Domain logic, content links | Vitest                                                      | `src/**/*.test.ts`       |
| Panels (no WebGL)           | Vitest + Testing Library                                    | `src/ui/*.test.tsx`      |
| User flows, real WebGL      | Playwright (desktop, tablet, mobile viewports; SwiftShader) | `e2e/`                   |
| Accessibility (axe)         | Playwright + `@axe-core/playwright`                         | `e2e/a11y.spec.ts`       |
| Initial JS budget           | Node script on `dist/`, with Vitest tests                   | `tools/perf/`            |
| First paint budget          | Lighthouse CI                                               | `lighthouserc.json`      |

Selection highlighting on a textured cut face is checked in two halves: the E2E tests select
structures by clicking their cut faces (the details panel opens), and the unit tests of
`cutFaceColor` and `emphasis` (`scene/structureLook.test.ts`, `scene/structureStyle.test.ts`)
check the colour and glow the selected cap gets. The rendered pixels are not compared: under
SwiftShader that would be brittle. Since SwiftShader is a software renderer, the E2E tests run
without post-processing (see Rendering), except `e2e/effects.spec.ts`: it sets the test-only
switch `window.__otoverseForceEffects = true` before the page loads (Playwright
`page.addInitScript`), which bypasses the software-rasterizer opt-out and the frame budget
(`scene/effectsPolicy.ts`), and checks that `Effects.tsx` mounts (it marks the canvas
`data-effects="on"`), renders a non-empty canvas, throws no page error and outlines the selected
structure, also when a link selects it and the model loads after the effects, and after switching
ears. Only a script
running in the page can set the flag: it is not read from the URL, so deep links cannot turn it
on.

## Deployment

`.github/workflows/deploy.yml` builds with `BASE_PATH=/<repo>/` and publishes `dist/` to GitHub
Pages, live at https://trussel.ch/otoverse/ (the account's custom Pages domain). Setup steps
are in the README.
