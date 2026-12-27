import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { ARRAYS, isArrayId } from '../content/arrays'
import { COCHLEA_STRUCTURES, type StructureContent } from '../content/cochleaStructures'
import { CONTACT_REFERENCES } from '../content/contacts'
import { arrayManifest } from '../content/manifest'
import { REFERENCES, type ReferenceId } from '../content/references'
import type { ReactNode } from 'react'
import { ContactTable } from './ContactTable'
import { CloseIcon, TargetIcon } from './icons'
import { ModelFacts } from './ModelFacts'

function StatusBadge({ status }: { status: StructureContent['geometry']['status'] }) {
  const styles =
    status === 'research-informed'
      ? 'bg-emerald-400/15 text-emerald-200 ring-emerald-300/30'
      : 'bg-amber-400/15 text-amber-200 ring-amber-300/30'
  return (
    <span
      className={`rounded-full px-2 py-0.5 text-[10px] font-semibold tracking-wide uppercase ring-1 ${styles}`}
    >
      {status === 'research-informed' ? 'Research-informed' : 'Illustrative'}
    </span>
  )
}

export function InfoPanel() {
  const { selected, side } = useExplorer()
  const dispatch = useExplorerDispatch()

  if (!selected) {
    return (
      <aside aria-label="About this model" className="panel pointer-events-auto w-72 p-5 xl:w-80">
        <h2 className="text-lg font-semibold tracking-tight">Cochlea Explorer</h2>
        <p className="mt-2 text-sm leading-relaxed text-ink-300">
          A procedurally generated model of the human cochlea, shown as a {side} ear. The two sides
          are exact mirror images of each other. Select a structure in the list, its label or the
          model to learn more.
        </p>
        <ModelFacts />
      </aside>
    )
  }

  if (isArrayId(selected)) {
    const { references, ...array } = ARRAYS[selected]
    return (
      <Details
        {...array}
        category="Cochlear implant"
        references={[...new Set([...references, ...CONTACT_REFERENCES])]}
      >
        <ContactTable id={selected} contacts={arrayManifest(selected).contacts} />
      </Details>
    )
  }

  const s = COCHLEA_STRUCTURES[selected]
  return (
    <Details {...s} category={s.fluid ? `${s.group} · ${s.fluid}` : s.group}>
      <div className="mt-4 flex gap-2">
        <button
          type="button"
          className="chip bg-white/5"
          onClick={() => dispatch({ type: 'focus', id: s.id })}
        >
          <TargetIcon /> Focus
        </button>
        <button
          type="button"
          className="chip bg-white/5"
          onClick={() => dispatch({ type: 'isolate', id: s.id })}
        >
          Isolate
        </button>
      </div>
    </Details>
  )
}

/** What the panel says of a structure or an array; `children` go between its text and sources. */
function Details({
  children,
  ...s
}: {
  name: string
  category: string
  color: string
  summary: string
  details: string[]
  clinical?: string
  geometry: StructureContent['geometry']
  references: ReferenceId[]
  children?: ReactNode
}) {
  const dispatch = useExplorerDispatch()
  return (
    <aside
      aria-label={`${s.name} details`}
      aria-live="polite"
      className="panel pointer-events-auto flex max-h-full w-72 flex-col xl:w-80 overflow-hidden"
    >
      <header className="flex items-start gap-3 px-5 pt-5">
        <span className="mt-1.5 size-3 shrink-0 rounded-full" style={{ background: s.color }} />
        <div className="min-w-0 flex-1">
          <p className="text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase">
            {s.category}
          </p>
          <h2 className="text-lg leading-snug font-semibold tracking-tight">{s.name}</h2>
        </div>
        <button
          type="button"
          className="grid size-8 place-items-center rounded-full text-ink-300 hover:bg-white/10 hover:text-white"
          aria-label="Close details"
          onClick={() => dispatch({ type: 'select', id: null })}
        >
          <CloseIcon />
        </button>
      </header>

      <div data-details-scroller className="min-h-0 overflow-y-auto px-5 pt-3 pb-5">
        <p className="text-sm leading-relaxed text-white/90">{s.summary}</p>
        <ul className="mt-3 space-y-2 text-sm leading-relaxed text-ink-300">
          {s.details.map((d) => (
            <li key={d} className="flex gap-2">
              <span className="mt-2 size-1 shrink-0 rounded-full bg-ink-400" />
              {d}
            </li>
          ))}
        </ul>

        {s.clinical && (
          <div className="mt-4 rounded-xl bg-white/5 p-3 text-sm leading-relaxed text-ink-300">
            <p className="mb-1 text-[10px] font-semibold tracking-[0.16em] text-accent-text uppercase">
              Clinical relevance
            </p>
            {s.clinical}
          </div>
        )}

        {children}

        <section className="mt-5 border-t border-white/10 pt-4">
          <div className="flex items-center justify-between">
            <h3 className="text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase">
              Model geometry
            </h3>
            <StatusBadge status={s.geometry.status} />
          </div>
          <p className="mt-2 text-xs leading-relaxed text-ink-400">{s.geometry.note}</p>
        </section>

        {s.references.length > 0 && (
          <section className="mt-4">
            <h3 className="text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase">
              References
            </h3>
            <ol className="mt-2 space-y-2 text-xs leading-relaxed text-ink-400">
              {s.references.map((r) => (
                <li key={r}>
                  <a
                    href={REFERENCES[r].url}
                    target="_blank"
                    rel="noreferrer"
                    className="underline decoration-white/20 underline-offset-2 hover:text-white"
                  >
                    {REFERENCES[r].citation}
                  </a>
                </li>
              ))}
            </ol>
          </section>
        )}
      </div>
    </aside>
  )
}
