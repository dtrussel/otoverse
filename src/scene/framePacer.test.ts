import { describe, expect, it } from 'vitest'
import { createFramePacer, type FenceContext } from './framePacer'

/** A WebGL2 context reduced to its fences; `finish()` completes all the GPU work queued so far. */
function fakeContext() {
  const pending = new Set<object>()
  const deleted = new Set<object>()
  let flushes = 0
  const gl: FenceContext & { finish(): void; readonly flushes: number; deleted: Set<object> } = {
    SYNC_GPU_COMMANDS_COMPLETE: 0x9117,
    SYNC_STATUS: 0x9114,
    SIGNALED: 0x9119,
    fenceSync() {
      const sync = {} as WebGLSync
      pending.add(sync)
      return sync
    },
    getSyncParameter(sync: WebGLSync) {
      return pending.has(sync) ? 0x9118 : 0x9119
    },
    deleteSync(sync: WebGLSync | null) {
      if (sync) deleted.add(sync)
    },
    flush() {
      flushes++
    },
    finish() {
      pending.clear()
    },
    get flushes() {
      return flushes
    },
    deleted,
  }
  return gl
}

describe('frame pacer', () => {
  it('lets the first frame through', () => {
    expect(createFramePacer(fakeContext()).ready()).toBe(true)
  })

  it('holds the next frame while the GPU is still drawing the last one', () => {
    const gl = fakeContext()
    const pacer = createFramePacer(gl)
    pacer.ready()
    pacer.submitted()
    expect(pacer.ready()).toBe(false)
    expect(pacer.ready()).toBe(false)
  })

  it('lets the next frame through once the GPU has finished the last one', () => {
    const gl = fakeContext()
    const pacer = createFramePacer(gl)
    pacer.submitted()
    gl.finish()
    expect(pacer.ready()).toBe(true)
    expect(gl.deleted.size).toBe(1)
  })

  it('sends the fence to the GPU right away, so that it can signal', () => {
    const gl = fakeContext()
    createFramePacer(gl).submitted()
    expect(gl.flushes).toBe(1)
  })

  it('never stalls without a fence (context lost)', () => {
    const gl = { ...fakeContext(), fenceSync: () => null }
    const pacer = createFramePacer(gl)
    pacer.submitted()
    expect(pacer.ready()).toBe(true)
  })
})
