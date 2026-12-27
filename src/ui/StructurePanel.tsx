import { useState } from 'react'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import {
  COCHLEA_STRUCTURE_IDS,
  COCHLEA_STRUCTURES,
  STRUCTURE_GROUPS,
  type StructureGroup,
} from '../content/cochleaStructures'
import { ImplantChoice } from './ImplantChoice'
import { ChevronIcon, EyeIcon, EyeOffIcon, LayersIcon } from './icons'

/** `collapsible` gives the panel its own Hide/Show button; the bottom sheet has one already. */
export function StructurePanel({ collapsible = true }: { collapsible?: boolean }) {
  const { display, selected, hovered } = useExplorer()
  const dispatch = useExplorerDispatch()
  const [open, setOpen] = useState(true)
  const [collapsed, setCollapsed] = useState<ReadonlySet<StructureGroup>>(new Set())
  const toggleGroup = (group: StructureGroup) =>
    setCollapsed((c) => {
      const next = new Set(c)
      if (!next.delete(group)) next.add(group)
      return next
    })

  return (
    <section
      aria-labelledby="structures-heading"
      className="panel pointer-events-auto flex max-h-full w-64 flex-col xl:w-72 overflow-hidden"
    >
      <header
        className={
          collapsible ? 'flex items-center justify-between gap-2 px-4 pt-3 pb-2' : 'sr-only'
        }
      >
        <h2
          id="structures-heading"
          className="flex items-center gap-2 text-xs font-semibold tracking-[0.14em] text-ink-300 uppercase"
        >
          <LayersIcon /> Structures
        </h2>
        {collapsible && (
          <button
            type="button"
            className="chip h-7 px-2"
            aria-expanded={open}
            aria-controls="structure-list"
            onClick={() => setOpen((o) => !o)}
          >
            {open ? 'Hide' : 'Show'}
          </button>
        )}
      </header>

      {open && (
        <div id="structure-list" className="min-h-0 overflow-y-auto px-2 pb-2">
          <ImplantChoice />
          {STRUCTURE_GROUPS.map((group) => {
            const listId = `structure-group-${group.replace(/\W+/g, '-').toLowerCase()}`
            const expanded = !collapsed.has(group)
            return (
              <div key={group} className="mb-1">
                <h3>
                  <button
                    type="button"
                    className="flex w-full items-center gap-1.5 rounded-md px-2 pt-2 pb-1 text-left text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase hover:text-ink-300"
                    aria-expanded={expanded}
                    aria-controls={listId}
                    onClick={() => toggleGroup(group)}
                  >
                    <ChevronIcon
                      width={12}
                      height={12}
                      className={`transition-transform ${expanded ? 'rotate-90' : ''}`}
                    />
                    {group}
                  </button>
                </h3>
                {/* Hidden rather than unmounted, so the button's aria-controls target exists. */}
                <ul id={listId} hidden={!expanded}>
                  {COCHLEA_STRUCTURE_IDS.filter((id) => COCHLEA_STRUCTURES[id].group === group).map(
                    (id) => {
                      const s = COCHLEA_STRUCTURES[id]
                      const d = display[id]
                      const isSelected = selected === id
                      return (
                        <li
                          key={id}
                          className={`rounded-xl px-2 py-1.5 transition-colors ${
                            isSelected ? 'bg-white/10' : hovered === id ? 'bg-white/5' : ''
                          }`}
                          onPointerEnter={() => dispatch({ type: 'hover', id })}
                          onPointerLeave={() => dispatch({ type: 'hover', id: null })}
                        >
                          <div className="flex items-center gap-2">
                            <button
                              type="button"
                              className={`flex min-w-0 flex-1 items-center gap-2 rounded-md text-left text-sm ${
                                d.visible ? 'text-white' : 'text-ink-400'
                              }`}
                              aria-pressed={isSelected}
                              onClick={() =>
                                dispatch({ type: 'select', id: isSelected ? null : id })
                              }
                            >
                              <span
                                className="size-2.5 shrink-0 rounded-full"
                                style={{ background: s.color, opacity: d.visible ? 1 : 0.35 }}
                              />
                              <span className="truncate">{s.name}</span>
                            </button>
                            <button
                              type="button"
                              className="grid size-7 place-items-center rounded-full text-ink-300 hover:bg-white/10 hover:text-white"
                              aria-label={`${d.visible ? 'Hide' : 'Show'} ${s.name}`}
                              aria-pressed={d.visible}
                              onClick={() => dispatch({ type: 'toggleVisible', id })}
                            >
                              {d.visible ? <EyeIcon /> : <EyeOffIcon />}
                            </button>
                          </div>
                          {d.visible && (
                            <label className="mt-1 flex items-center gap-2 pl-[18px] text-[10px] text-ink-400">
                              <input
                                type="range"
                                aria-label={`Opacity of ${s.name}`}
                                min={0.05}
                                max={1}
                                step={0.05}
                                value={d.opacity}
                                onChange={(e) =>
                                  dispatch({
                                    type: 'setOpacity',
                                    id,
                                    opacity: Number(e.target.value),
                                  })
                                }
                              />
                              <span className="w-8 text-right font-mono tabular-nums">
                                {Math.round(d.opacity * 100)}%
                              </span>
                            </label>
                          )}
                        </li>
                      )
                    },
                  )}
                </ul>
              </div>
            )
          })}
          <div className="flex gap-1 border-t border-white/10 px-1 pt-2">
            <button type="button" className="chip" onClick={() => dispatch({ type: 'showAll' })}>
              Show all
            </button>
            <button
              type="button"
              className="chip"
              onClick={() => dispatch({ type: 'resetDisplay' })}
            >
              Reset display
            </button>
          </div>
        </div>
      )}
    </section>
  )
}
