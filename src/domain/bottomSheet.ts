/**
 * The bottom sheet of the narrow layout: which of its panels is open, if any. A phone has room
 * for one at a time, so selecting a structure decides which one the user most likely wants.
 */
export type SheetPanel = 'structures' | 'details'

/** A deep link that selects a structure opens on its details, as the wide layout shows them. */
export function initialPanel(selected: string | null): SheetPanel | null {
  return selected === null ? null : 'details'
}

/** The panel's own button: opens it (in place of the other one) or closes it. */
export function togglePanel(open: SheetPanel | null, panel: SheetPanel): SheetPanel | null {
  return open === panel ? null : panel
}

/**
 * After the selection changed. The structure list stays open, so that several structures can be
 * tried in a row; otherwise a selection opens its details, and clearing it closes them.
 */
export function panelAfterSelection(
  open: SheetPanel | null,
  selected: string | null,
): SheetPanel | null {
  return open === 'structures' ? open : initialPanel(selected)
}
