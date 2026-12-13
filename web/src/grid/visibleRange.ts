/** Half-open row index range [start, end). */
export interface VisibleRange {
  start: number;
  end: number;
}

/**
 * Rows to mount for a scroll position, clamped to [0, rowCount).
 *
 * TODO: implement.
 */
export function getVisibleRange(
  _scrollTop: number,
  _viewportHeight: number,
  _rowHeight: number,
  _rowCount: number,
  _overscan: number,
): VisibleRange {
  throw new Error('TODO: getVisibleRange');
}
