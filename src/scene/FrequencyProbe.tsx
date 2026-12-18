import { Html } from '@react-three/drei'

export function FrequencyProbe({ point, text }: { point: [number, number, number]; text: string }) {
  return (
    <Html position={point} center zIndexRange={[30, 20]} style={{ pointerEvents: 'none' }}>
      <div className="-translate-y-6 rounded-md bg-ink-950/90 px-2 py-1 font-mono text-[11px] whitespace-nowrap text-white shadow-lg ring-1 ring-white/15">
        {text}
      </div>
    </Html>
  )
}
