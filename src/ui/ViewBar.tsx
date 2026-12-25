import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { CAMERA_VIEWS, VIEW_ORDER } from '../content/views'
import { ResetIcon } from './icons'

export function ViewBar() {
  const { viewRequest } = useExplorer()
  const dispatch = useExplorerDispatch()
  return (
    <nav
      aria-label="Camera views"
      className="panel pointer-events-auto flex items-center gap-1 p-1.5 max-md:max-w-full max-md:overflow-x-auto max-md:*:shrink-0"
    >
      {VIEW_ORDER.map((id) => {
        const v = CAMERA_VIEWS[id]
        const active = viewRequest.view === id
        return (
          <button
            key={id}
            type="button"
            title={v.description}
            aria-pressed={active}
            className={`chip ${active ? 'bg-white text-ink-950 hover:bg-white hover:text-ink-950' : ''}`}
            onClick={() => dispatch({ type: 'requestView', view: id })}
          >
            {v.label}
          </button>
        )
      })}
      <span className="mx-1 h-5 w-px bg-white/10" />
      <button
        type="button"
        className="chip"
        title="Reset camera (R)"
        onClick={() => dispatch({ type: 'requestView', view: 'overview' })}
      >
        <ResetIcon /> Reset
      </button>
    </nav>
  )
}
