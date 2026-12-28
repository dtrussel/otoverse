import { useEffect, useRef, useState, type ReactNode, type Ref } from 'react'
import { useExplorer } from '../app/explorerStore'
import { partContent } from '../content/arrays'
import { initialPanel, panelAfterSelection, togglePanel } from '../domain/bottomSheet'
import type { SheetPanel } from '../domain/bottomSheet'
import { ChevronIcon, InfoIcon, LayersIcon } from './icons'
import { InfoPanel } from './InfoPanel'
import { StructurePanel } from './StructurePanel'

const PANEL_ID: Record<SheetPanel, string> = {
  structures: 'sheet-structures',
  details: 'sheet-details',
}

function PanelButton({
  panel,
  open,
  onToggle,
  label,
  ref,
  children,
}: {
  panel: SheetPanel
  open: boolean
  onToggle: () => void
  /** Accessible name, where the text alone does not say what opens. */
  label?: string | undefined
  ref: Ref<HTMLButtonElement>
  children: ReactNode
}) {
  return (
    <button
      ref={ref}
      type="button"
      className={`flex h-12 min-w-0 flex-1 items-center justify-center gap-2 px-3 text-sm font-medium transition-colors -outline-offset-2 ${
        open ? 'bg-white/10 text-white' : 'text-ink-300'
      }`}
      aria-label={label}
      aria-expanded={open}
      aria-controls={PANEL_ID[panel]}
      onClick={onToggle}
    >
      {children}
      <ChevronIcon
        className={`shrink-0 transition-transform ${open ? 'rotate-90' : '-rotate-90'}`}
      />
    </button>
  )
}

/**
 * The structure and information panels on a narrow screen: a bar at the bottom edge with a
 * button for each, and the open one above the fold of the sheet. It is not modal: the scene, the
 * view bar and the toolbar stay usable, so focus is never trapped. Opening leaves the focus on
 * the button, with the panel next in the tab order; closing hands focus lost with the panel's
 * content back to that button.
 */
export function BottomSheet() {
  const { selected, selections, array, arrayLoad } = useExplorer()
  const part = selected && partContent(selected)
  const [open, setOpen] = useState(() => initialPanel(selected))
  // Choosing the selected structure again counts too: its details may have been closed since.
  const [last, setLast] = useState({ selected, selections })
  if (selected !== last.selected || selections !== last.selections) {
    setLast({ selected, selections })
    setOpen(panelAfterSelection(open, selected))
  }
  // The structure list says that the array failed to load, and offers to try again.
  const failed = array !== null && arrayLoad === 'failed'
  const [hadFailed, setHadFailed] = useState(false)
  if (failed !== hadFailed) {
    setHadFailed(failed)
    if (failed) setOpen('structures')
  }

  // Escape also clears the selection (useKeyboardShortcuts), but not from within a slider.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(null)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const buttons = useRef<Partial<Record<SheetPanel, HTMLButtonElement | null>>>({})
  const previous = useRef(open)
  useEffect(() => {
    const closed = previous.current
    previous.current = open
    if (open !== null || closed === null) return
    // The focused element is now hidden, or gone (then the body has the focus).
    const focused = document.activeElement
    const lost = focused === document.body || focused?.closest(`#${PANEL_ID[closed]}`)
    if (lost) buttons.current[closed]?.focus({ preventScroll: true })
  }, [open])

  const toggle = (panel: SheetPanel) => () => setOpen(togglePanel(open, panel))

  return (
    <div
      className={`pointer-events-auto flex shrink-0 flex-col overflow-hidden rounded-t-2xl border-t border-white/10 bg-ink-900/90 shadow-2xl shadow-black/40 backdrop-blur-xl ${
        open ? 'h-1/2 animate-sheet-open' : ''
      }`}
    >
      <div className="flex shrink-0 divide-x divide-white/10">
        <PanelButton
          panel="structures"
          open={open === 'structures'}
          onToggle={toggle('structures')}
          ref={(el) => {
            buttons.current.structures = el
          }}
        >
          <LayersIcon className="shrink-0" />
          Structures
        </PanelButton>
        <PanelButton
          panel="details"
          open={open === 'details'}
          onToggle={toggle('details')}
          label={part ? `Details: ${part.name}` : undefined}
          ref={(el) => {
            buttons.current.details = el
          }}
        >
          {part ? (
            <>
              <span className="size-2.5 shrink-0 rounded-full" style={{ background: part.color }} />
              <span className="truncate">{part.name}</span>
            </>
          ) : (
            <>
              <InfoIcon className="shrink-0" />
              About
            </>
          )}
        </PanelButton>
      </div>

      {/* Hidden rather than unmounted: aria-controls keeps its target, folded groups stay folded. */}
      <div
        id={PANEL_ID.structures}
        hidden={open !== 'structures'}
        className="sheet-panel min-h-0 flex-1"
      >
        <StructurePanel collapsible={false} />
      </div>
      {/* The text about the model has nothing to focus, so the keyboard scrolls the group. */}
      <div
        id={PANEL_ID.details}
        hidden={open !== 'details'}
        className="sheet-panel min-h-0 flex-1 overflow-y-auto -outline-offset-2"
        {...(selected ? {} : { tabIndex: 0, role: 'group', 'aria-label': 'About' })}
      >
        <InfoPanel />
      </div>
    </div>
  )
}
