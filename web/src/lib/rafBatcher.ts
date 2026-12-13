export interface Batcher<T> {
  push: (item: T) => void;
  /** Cancel any pending frame and discard queued items. */
  dispose: () => void;
}

export interface FrameScheduler {
  request: (callback: () => void) => number;
  cancel: (handle: number) => void;
}

/**
 * Coalesce items so flush runs at most once per animation frame, receiving
 * everything pushed since the previous flush, in order.
 *
 * TODO: implement. The scheduler is injected so tests can step frames by hand;
 * default it to requestAnimationFrame / cancelAnimationFrame. Note that rAF
 * pauses in background tabs, so the queue must not grow without bound.
 */
export function createRafBatcher<T>(
  _flush: (items: readonly T[]) => void,
  _scheduler?: FrameScheduler,
): Batcher<T> {
  throw new Error('TODO: createRafBatcher');
}
