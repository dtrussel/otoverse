import { Html } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect } from 'react'
import { useExplorer } from '../app/explorerStore'
import { contactValues } from '../content/contacts'
import { arrayContact } from '../content/manifest'
import { isKeptBySection } from '../content/section'
import { onSide } from '../domain/earSide'

/**
 * The values of the selected contact and of the one pointed at, beside each on the model, whether
 * or not labels are shown. One that the section cut away is marked as such. For the eye only: the
 * table in the details says the same, with a button for every contact.
 */
export function ContactTags() {
  const { array, arrayLoad, contact, hovered, hoveredContact, showSection, side } = useExplorer()
  const invalidate = useThree((s) => s.invalidate)
  // As for the labels: drei's Html stays blank if mounted before this exists.
  const connected = useThree((s) => s.events.connected != null)
  const pointed = hovered === array ? hoveredContact : null
  useEffect(() => invalidate(), [contact, pointed, showSection, connected, invalidate])
  if (array === null || arrayLoad !== 'ready' || !connected) return null

  return [...new Set([contact, pointed])].map((number) => {
    const shown = number === null ? undefined : arrayContact(array, number)
    if (!shown) return null
    const position = onSide(shown.platePosition, side)
    const cutAway = showSection && !isKeptBySection(position, side)
    const { angle, frequency } = contactValues(shown)
    return (
      <Html
        key={shown.number}
        position={position}
        zIndexRange={number === pointed ? [30, 29] : [28, 27]}
        style={{ pointerEvents: 'none' }}
      >
        {/* Ends at the contact: a line from there to the values, which stay clear of it. */}
        <div
          aria-hidden
          data-testid={`contact-tag-${number}`}
          className="absolute -translate-x-1/2 -translate-y-full"
        >
          <div
            className={`rounded-md px-2 py-1 text-[11px] whitespace-nowrap shadow-lg ring-1 ring-white/20 ${
              number === contact ? 'bg-white text-ink-950' : 'bg-ink-950/90 text-white'
            }`}
          >
            <span className="font-semibold">Contact {number}</span>
            <span className="ml-1.5 font-mono tabular-nums">
              {angle} · {frequency}
            </span>
            {cutAway && <span className="block">Cut away by the section</span>}
          </div>
          <div
            className={`mx-auto h-7 w-0 border-l-2 border-white drop-shadow-[0_0_1px_black] ${
              cutAway ? 'border-dashed' : ''
            }`}
          />
        </div>
      </Html>
    )
  })
}
