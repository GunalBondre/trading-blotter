import type { ReactNode } from 'react';

export interface Column<T> {
  key: string;
  header: string;
  /** Fixed pixel width, so live updates never reflow the grid. */
  width: number;
  align?: 'left' | 'right';
  render: (row: T) => ReactNode;
}

export interface VirtualizedTableProps<T> {
  label: string;
  columns: readonly Column<T>[];
  rows: readonly T[];
  rowHeight: number;
  getRowKey: (row: T) => string | number;
  /** Extra rows rendered above and below the viewport. */
  overscan?: number;
}

/**
 * Fixed-row-height virtualized grid.
 *
 * TODO: render only getVisibleRange(...) rows (grid/visibleRange.ts) inside a
 * spacer of height rows.length * rowHeight; memoise rows so an update
 * re-renders only the rows that changed; set aria-rowcount and aria-rowindex.
 * Only the header is rendered today.
 */
export function VirtualizedTable<T>({ label, columns, rows }: VirtualizedTableProps<T>) {
  return (
    <div className="grid" role="grid" aria-label={label} tabIndex={0}>
      <div className="grid-row grid-header" role="row">
        {columns.map((column) => (
          <div
            key={column.key}
            className={`grid-cell align-${column.align ?? 'left'}`}
            role="columnheader"
            style={{ width: column.width }}
          >
            {column.header}
          </div>
        ))}
      </div>
      <div className="grid-empty">
        {rows.length === 0 ? 'No orders' : `${rows.length} orders: row rendering not implemented`}
      </div>
    </div>
  );
}
