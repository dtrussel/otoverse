import { useRef } from 'react'
import { arrayAction, useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { ARRAY_IDS, ARRAYS } from '../content/arrays'

/**
 * Which electrode array is shown, if any. Choosing the one shown again brings its details back,
 * so these are buttons rather than radio buttons. Also says how loading its file goes.
 */
export function ImplantChoice() {
  const { array, arrayLoad, sceneFailed } = useExplorer()
  const dispatch = useExplorerDispatch()
  const shown = useRef<HTMLButtonElement>(null)
  // Without a scene there is nothing to load it into; the scene's own message says so.
  const load = array === null || sceneFailed ? null : arrayLoad

  return (
    <div className="mb-1 border-b border-white/10 px-2 pt-1 pb-2">
      <h3
        id="implant-heading"
        className="pb-1 text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase"
      >
        Implant
      </h3>
      <div role="group" aria-labelledby="implant-heading" className="-mx-1 flex flex-wrap gap-0.5">
        {[null, ...ARRAY_IDS].map((id) => (
          <button
            key={id ?? 'none'}
            ref={id !== null && id === array ? shown : undefined}
            type="button"
            aria-pressed={id === array}
            // Tells it apart from the structure group of the same name.
            aria-label={id ? `${ARRAYS[id].choice} array` : undefined}
            className={`chip px-2.5 whitespace-nowrap ${
              id === array ? 'bg-white text-ink-950 hover:bg-white hover:text-ink-950' : ''
            }`}
            onClick={() => dispatch(arrayAction(id))}
          >
            {id ? ARRAYS[id].choice : 'None'}
          </button>
        ))}
      </div>
      {/* Always rendered: live regions must exist before their content changes. */}
      <p role="status" className="text-xs text-ink-300">
        {load === 'loading' && <span className="block pt-1.5">Loading the array…</span>}
      </p>
      {array !== null && load === 'failed' && (
        <div role="alert" className="mt-2 rounded-xl bg-white/5 p-3">
          <p className="text-xs leading-relaxed text-ink-300">
            The array could not be loaded. Check your connection; the cochlea keeps working.
          </p>
          <button
            type="button"
            className="chip mt-2 bg-white/10 text-white"
            onClick={() => {
              dispatch({ type: 'arrayLoad', array, status: 'loading' })
              // This button goes away: hand its focus on.
              shown.current?.focus()
            }}
          >
            Try again
          </button>
        </div>
      )}
    </div>
  )
}
