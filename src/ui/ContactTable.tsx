import { useEffect, useRef } from 'react'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { ARRAYS, type ArrayId } from '../content/arrays'
import { CONTACT_NOTES, contactValues } from '../content/contacts'
import type { ManifestContact } from '../content/manifest'

/** Room left beside a row scrolled into view: its neighbour shows that the table goes on (px). */
const ROW_MARGIN = 40

/**
 * Scrolls the details until the row shows. Not `scrollIntoView`: that also scrolls the page, which
 * is not meant to move, while the bottom sheet slides in from below it.
 */
function scrollIntoDetails(row: HTMLElement) {
  const scroller = row.closest('[data-details-scroller]')
  if (!scroller) return
  const { top, bottom } = scroller.getBoundingClientRect()
  const { top: rowTop, bottom: rowBottom } = row.getBoundingClientRect()
  if (rowBottom > bottom) scroller.scrollTop += rowBottom - bottom + ROW_MARGIN
  else if (rowTop < top) scroller.scrollTop += rowTop - top - ROW_MARGIN
}

/**
 * Every contact of an array with its values. Each is a button that selects it, on the model too;
 * pointing at its row, or focusing it, points at it there. A contact selected elsewhere is
 * scrolled into view.
 */
export function ContactTable({ id, contacts }: { id: ArrayId; contacts: ManifestContact[] }) {
  const { selected, contact, hovered, hoveredContact } = useExplorer()
  const dispatch = useExplorerDispatch()
  const pressed = selected === id ? contact : null
  const pointed = hovered === id ? hoveredContact : null
  const pressedRow = useRef<HTMLTableRowElement>(null)
  useEffect(() => {
    if (pressed !== null && pressedRow.current) scrollIntoDetails(pressedRow.current)
  }, [pressed])

  // A row that goes away under the pointer, or with the focus, reports no leaving.
  useEffect(() => () => dispatch({ type: 'hover', id: null }), [dispatch])

  const point = (contact: number) => () => dispatch({ type: 'hover', id, contact })
  const leave = () => dispatch({ type: 'hover', id: null })

  return (
    <section aria-labelledby="contacts-heading" className="mt-5 border-t border-white/10 pt-4">
      <h3
        id="contacts-heading"
        className="text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase"
      >
        Contacts
      </h3>
      <table aria-labelledby="contacts-heading" className="mt-2 w-full text-left text-sm">
        <thead className="align-bottom text-xs text-ink-400">
          <tr>
            <th scope="col" className="pb-1 pl-2 font-medium">
              Contact
            </th>
            <th scope="col" className="pb-1 pl-2 text-right font-medium">
              Angular insertion depth
            </th>
            <th scope="col" className="pr-2 pb-1 pl-2 text-right font-medium">
              Place frequency
            </th>
          </tr>
        </thead>
        <tbody className="font-mono text-xs tabular-nums">
          {contacts.map((c) => {
            const { angle, frequency } = contactValues(c)
            const isPressed = c.number === pressed
            const isPointed = c.number === pointed
            return (
              <tr
                key={c.number}
                ref={isPressed ? pressedRow : undefined}
                data-pointed={isPointed || undefined}
                // Positioned, so that the button can cover the row.
                className={`relative ${
                  isPressed
                    ? 'bg-white text-ink-950'
                    : `text-ink-300 ${isPointed ? 'bg-white/15 text-white' : ''}`
                }`}
                onPointerEnter={point(c.number)}
                onPointerLeave={leave}
              >
                <th scope="row" className="rounded-l-lg p-0 font-semibold">
                  <button
                    type="button"
                    aria-pressed={isPressed}
                    aria-label={`Contact ${c.number}`}
                    className="block w-full rounded-lg px-2 py-1.5 text-left after:absolute after:inset-0"
                    onClick={() =>
                      dispatch({ type: 'select', id, contact: isPressed ? null : c.number })
                    }
                    onFocus={point(c.number)}
                    onBlur={leave}
                  >
                    {c.number}
                  </button>
                </th>
                <td className="px-2 text-right">{angle}</td>
                <td className="rounded-r-lg px-2 text-right">{frequency}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
      <div className="mt-3 space-y-2 text-xs leading-relaxed text-ink-400">
        {[ARRAYS[id].angles, ...CONTACT_NOTES].map((note) => (
          <p key={note}>{note}</p>
        ))}
      </div>
    </section>
  )
}
