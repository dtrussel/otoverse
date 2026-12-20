import { manifestDerived as derived, manifestParameter as param } from '../content/manifest'

const FACTS: { label: string; value: string; kind: 'sourced' | 'model' }[] = [
  {
    label: 'Angular length',
    value: `${param('angular_length').value}° (${derived('turns').toFixed(2)} turns)`,
    kind: 'sourced',
  },
  {
    label: 'Lateral wall length (to helicotrema)',
    value: `${derived('lateralWallLengthToHelicotrema_mm')} mm`,
    kind: 'model',
  },
  {
    label: 'Basilar membrane length',
    value: `${derived('basilarMembraneLength_mm')} mm`,
    kind: 'model',
  },
  { label: 'Model height', value: `${derived('modelHeight_mm')} mm`, kind: 'model' },
]

export function ModelFacts() {
  return (
    <div className="mt-4">
      <dl className="divide-y divide-white/5 text-sm">
        {FACTS.map((f) => (
          <div key={f.label} className="flex items-baseline justify-between gap-3 py-1.5">
            <dt className="text-ink-300">
              {f.label}
              <sup
                className={`ml-1 text-[9px] font-semibold uppercase ${f.kind === 'sourced' ? 'text-emerald-300' : 'text-amber-300'}`}
                title={
                  f.kind === 'sourced'
                    ? 'Literature mean used as input'
                    : 'Output of the illustrative model'
                }
              >
                {f.kind}
              </sup>
            </dt>
            <dd className="font-mono text-xs tabular-nums">{f.value}</dd>
          </div>
        ))}
      </dl>
      <p className="mt-3 text-[11px] leading-relaxed text-ink-400">
        Inputs: literature means from Agrawal et al. (2026) and Erixon et al. (2009). Other
        dimensions are illustrative; “model” values are outputs of this simplified geometry, not
        measurements.
      </p>
      <p className="mt-3 text-[11px] text-ink-400">
        Drag to orbit · right-drag or two-finger drag to pan · scroll or pinch to zoom.
      </p>
    </div>
  )
}
