import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { EAR_SIDES } from '../domain/earSide'

/** Shows which ear the model is, and switches to the other. */
export function EarSideSwitch() {
  const { side } = useExplorer()
  const dispatch = useExplorerDispatch()
  return (
    <div role="group" aria-label="Ear shown" className="flex items-center gap-0.5">
      {EAR_SIDES.map((s) => (
        <button
          key={s}
          type="button"
          aria-pressed={s === side}
          className={`chip whitespace-nowrap max-md:px-2.5 ${s === side ? 'bg-white text-ink-950 hover:bg-white hover:text-ink-950' : ''}`}
          onClick={() => dispatch({ type: 'setSide', side: s })}
        >
          {s === 'left' ? 'Left' : 'Right'} ear
        </button>
      ))}
    </div>
  )
}
