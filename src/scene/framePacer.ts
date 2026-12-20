/** The part of a WebGL2 context the pacer uses. */
export type FenceContext = Pick<
  WebGL2RenderingContext,
  | 'SYNC_GPU_COMMANDS_COMPLETE'
  | 'SYNC_STATUS'
  | 'SIGNALED'
  | 'fenceSync'
  | 'getSyncParameter'
  | 'deleteSync'
  | 'flush'
>

/**
 * Keeps at most one frame queued on the GPU. Without it, the page can ask for frames faster
 * than a slow GPU (a software rasterizer above all) draws them: a camera flight then queues a
 * dozen frames of seconds each, and everything waiting on the GPU (the next frame on screen,
 * a screenshot) waits for the whole queue. Held back, a flight draws fewer frames, each one
 * where the camera is by then.
 */
export interface FramePacer {
  /** Whether the GPU has finished the last frame submitted, so that a new one may be drawn. */
  ready(): boolean
  /** Report that a frame was just submitted. */
  submitted(): void
}

export function createFramePacer(gl: FenceContext): FramePacer {
  let fence: WebGLSync | null = null
  return {
    ready() {
      if (!fence) return true
      if (gl.getSyncParameter(fence, gl.SYNC_STATUS) !== gl.SIGNALED) return false
      gl.deleteSync(fence)
      fence = null
      return true
    },
    submitted() {
      if (fence) gl.deleteSync(fence)
      fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0)
      // A fence only signals once the GPU has received it.
      gl.flush()
    },
  }
}
