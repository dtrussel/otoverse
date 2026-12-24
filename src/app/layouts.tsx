import type { Insets } from '../domain/layout'
import { BottomSheet } from '../ui/BottomSheet'
import { ClearArea } from '../ui/ClearArea'
import { InfoPanel } from '../ui/InfoPanel'
import { StructurePanel } from '../ui/StructurePanel'
import { TonotopyLegend } from '../ui/Toolbar'
import { ViewBar } from '../ui/ViewBar'

function Disclaimer() {
  return (
    <p className="pointer-events-auto rounded-full bg-ink-950/80 px-2 py-0.5 text-center text-[10px] text-ink-300 backdrop-blur-sm max-md:rounded-lg max-md:text-balance">
      For education and visualization only · simplified geometry, not for clinical use
    </p>
  )
}

/** Panels beside the model, the view bar below it. */
export function WideLayout() {
  return (
    <>
      <main className="flex min-h-0 flex-1 items-stretch justify-between gap-3">
        <div className="flex min-h-0 flex-col justify-start">
          <StructurePanel />
        </div>
        <div className="flex min-h-0 flex-col justify-start gap-3">
          <TonotopyLegend />
          <InfoPanel />
        </div>
      </main>

      <footer className="flex flex-col items-center gap-2">
        <ViewBar />
        <Disclaimer />
      </footer>
    </>
  )
}

/** The panels in a bottom sheet, the view bar right above it whether it is open or closed. */
export function NarrowLayout({ onCovered }: { onCovered: (covered: Insets | null) => void }) {
  return (
    <main className="-mx-3 -mb-3 flex min-h-0 flex-1 flex-col sm:-mx-4 sm:-mb-4">
      <div className="px-3">
        <TonotopyLegend />
      </div>
      <ClearArea onChange={onCovered} />
      <div className="flex flex-col items-center gap-1.5 px-3 pb-2">
        <ViewBar />
        <Disclaimer />
      </div>
      <BottomSheet />
    </main>
  )
}
