import { useEffect, useState } from 'react'
import {
  SECTION_ACTION,
  TONOTOPY_ACTION,
  useExplorer,
  useExplorerDispatch,
} from '../app/explorerStore'
import { TONOTOPY_GRADIENT } from '../content/tonotopyScale'
import { greenwoodFrequency, formatFrequency } from '../domain/greenwood'
import { EarSideSwitch } from './EarSideSwitch'
import { LinkIcon } from './icons'

function Toggle({ label, on, onClick }: { label: string; on: boolean; onClick: () => void }) {
  return (
    <button type="button" role="switch" aria-checked={on} className="chip" onClick={onClick}>
      <span
        className={`relative inline-block h-4 w-7 shrink-0 rounded-full transition-colors ${on ? 'bg-accent' : 'bg-white/15'}`}
      >
        <span
          className={`absolute top-0.5 left-0 size-3 rounded-full bg-white transition-transform ${on ? 'translate-x-3.5' : 'translate-x-0.5'}`}
        />
      </span>
      {label}
    </button>
  )
}

/** Copies the current URL; the address bar always holds the deep link (see useDeepLinkSync). */
function CopyLinkButton() {
  // `n` gives each message a fresh text node, so a repeated message is announced again.
  const [message, setMessage] = useState({ text: '', n: 0 })

  useEffect(() => {
    if (!message.text) return
    const timer = setTimeout(() => setMessage((m) => ({ ...m, text: '' })), 2500)
    return () => clearTimeout(timer)
  }, [message])

  const say = (text: string) => setMessage((m) => ({ text, n: m.n + 1 }))
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href)
      say('Link copied')
    } catch {
      // No clipboard API (insecure context) or permission denied.
      say('Copy the address bar to share')
    }
  }

  return (
    <>
      <button type="button" className="chip" onClick={() => void copy()}>
        <LinkIcon />
        <span className="max-md:sr-only">Copy link</span>
      </button>
      {/* Always rendered: live regions must exist before their content changes. */}
      <span
        role="status"
        className="text-[11px] text-ink-300 max-md:absolute max-md:top-full max-md:right-0 max-md:mt-1"
      >
        {message.text && (
          <span
            key={message.n}
            className="px-1 max-md:rounded-md max-md:bg-ink-950/80 max-md:py-0.5"
          >
            {message.text}
          </span>
        )}
      </span>
    </>
  )
}

/** `earSide`: whether the ear switch fits in here; on a phone it stands beside the title. */
export function Toolbar({ earSide = true }: { earSide?: boolean }) {
  const { showLabels, showTonotopy, showSection } = useExplorer()
  const dispatch = useExplorerDispatch()
  return (
    <div className="panel pointer-events-auto relative flex items-center gap-1 p-1.5 max-md:w-full max-md:flex-wrap max-md:justify-between max-md:gap-0 max-md:p-1 max-md:*:px-2">
      {earSide && <EarSideSwitch />}
      <Toggle label="Labels" on={showLabels} onClick={() => dispatch({ type: 'toggleLabels' })} />
      <Toggle label="Tonotopy" on={showTonotopy} onClick={() => dispatch(TONOTOPY_ACTION)} />
      <Toggle label="Section" on={showSection} onClick={() => dispatch(SECTION_ACTION)} />
      <CopyLinkButton />
    </div>
  )
}

export function TonotopyLegend() {
  const { showTonotopy } = useExplorer()
  if (!showTonotopy) return null
  return (
    <section
      className="panel pointer-events-auto w-72 p-3 max-md:w-full xl:w-80"
      aria-label="Tonotopy legend"
    >
      <p className="text-[10px] font-semibold tracking-[0.16em] text-ink-400 uppercase">
        Characteristic frequency
        <span className="tracking-normal normal-case md:hidden"> · Greenwood (1990)</span>
      </p>
      <div className="mt-2 h-2 rounded-full" style={{ background: TONOTOPY_GRADIENT }} />
      <div className="mt-1 flex justify-between font-mono text-[10px] text-ink-300">
        <span>{formatFrequency(greenwoodFrequency(0))} · apex</span>
        <span>base · {formatFrequency(greenwoodFrequency(1))}</span>
      </div>
      <p className="mt-2 text-[11px] leading-relaxed text-ink-400 max-md:hidden">
        Greenwood (1990) human function on the basilar membrane. The scala media is made
        see-through; hover the membrane to read values.
      </p>
    </section>
  )
}
