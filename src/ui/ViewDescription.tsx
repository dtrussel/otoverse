import { useExplorer } from '../app/explorerStore'
import { ARRAYS } from '../content/arrays'
import { CAMERA_VIEWS } from '../content/views'

/** Id of the description, so the 3D view can point to it (`aria-describedby`). */
export const VIEW_DESCRIPTION_ID = 'view-description'

/**
 * What the current view shows, in words: read out politely whenever the view changes (a view
 * button, the Section switch, Reset, a followed link) the ear or the array shown,
 * and describing the 3D view meanwhile.
 * Visually hidden: sighted users see the view itself. It has no name of its own, which would
 * replace its text as the description.
 */
export function ViewDescription() {
  const { viewRequest, side, array, arrayLoad } = useExplorer()
  const { label, narration } = CAMERA_VIEWS[viewRequest.view]
  return (
    <p id={VIEW_DESCRIPTION_ID} role="status" className="sr-only">
      {label} view. {narration} Showing the {side} ear.
      {array && arrayLoad === 'ready' && ` ${ARRAYS[array].narration}`}
    </p>
  )
}
