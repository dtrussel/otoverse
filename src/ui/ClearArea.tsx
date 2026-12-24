import { useEffect, useEffectEvent, useRef } from 'react'

export interface CoveredEdges {
  top: number
  bottom: number
}

/**
 * Fills the space that the controls of the narrow layout leave free, and reports how much of the
 * window they cover above and below it, so that the scene can centre the model there.
 */
export function ClearArea({ onChange }: { onChange: (covered: CoveredEdges | null) => void }) {
  const ref = useRef<HTMLDivElement>(null)
  const report = useEffectEvent(onChange)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const observer = new ResizeObserver(() => {
      const { top, bottom } = el.getBoundingClientRect()
      report({ top, bottom: window.innerHeight - bottom })
    })
    observer.observe(el)
    return () => {
      observer.disconnect()
      report(null)
    }
  }, [])
  return <div ref={ref} className="min-h-0 flex-1" />
}
