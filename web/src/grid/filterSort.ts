import type { OrderRow, OrderStatus, Side } from '../types';

export interface BlotterFilter {
  /** Case-insensitive match on symbol, trader or client order id. */
  text: string;
  /** Empty set means all statuses. */
  statuses: ReadonlySet<OrderStatus>;
  side: Side | null;
}

export interface SortSpec {
  key: keyof OrderRow;
  direction: 'asc' | 'desc';
}

/**
 * Filtered and sorted view of rows. Must not mutate the input. Ties break on id
 * so rows do not jitter between updates. Decimal columns compare numerically,
 * not as strings.
 *
 * TODO: implement.
 */
export function applyFilterSort(
  _rows: readonly OrderRow[],
  _filter: BlotterFilter,
  _sort: readonly SortSpec[],
): readonly OrderRow[] {
  throw new Error('TODO: applyFilterSort');
}
