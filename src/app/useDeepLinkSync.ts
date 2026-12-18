import { useEffect, useEffectEvent } from 'react'
import { serialize } from '../domain/deepLink'
import { useExplorer, useExplorerDispatch } from './explorerStore'

const currentHash = () => window.location.hash.replace(/^#/, '')

/**
 * Keeps the URL hash equal to the shareable state (ADR-0004). Writes use replaceState so
 * scene changes never add history entries; a hash changed from outside (typed, followed
 * link) is restored into the explorer.
 */
export function useDeepLinkSync() {
  const state = useExplorer()
  const dispatch = useExplorerDispatch()
  const hash = serialize(state)

  // Runs on every state change, not only when `hash` changes: restoring a broken link
  // yields the same (default) hash, and the URL must still be cleaned up.
  useEffect(() => {
    if (currentHash() === hash) return
    const { pathname, search } = window.location
    window.history.replaceState(
      window.history.state,
      '',
      `${pathname}${search}${hash ? `#${hash}` : ''}`,
    )
  }, [hash, state])

  const onHashChange = useEffectEvent(() => {
    if (currentHash() !== hash) dispatch({ type: 'restoreLink', hash: window.location.hash })
  })

  useEffect(() => {
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])
}
