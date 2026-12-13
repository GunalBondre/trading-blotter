import type { OrderRow } from '../types';
import { type Column, VirtualizedTable } from './VirtualizedTable';

const COLUMNS: readonly Column<OrderRow>[] = [
  { key: 'updated_at', header: 'Time', width: 110, render: (o) => o.updated_at },
  { key: 'symbol', header: 'Symbol', width: 80, render: (o) => o.symbol },
  { key: 'side', header: 'Side', width: 60, render: (o) => o.side },
  { key: 'quantity', header: 'Qty', width: 90, align: 'right', render: (o) => o.quantity },
  {
    key: 'filled_quantity',
    header: 'Filled',
    width: 90,
    align: 'right',
    render: (o) => o.filled_quantity,
  },
  {
    key: 'limit_price',
    header: 'Limit',
    width: 100,
    align: 'right',
    render: (o) => o.limit_price ?? 'MKT',
  },
  {
    key: 'avg_fill_price',
    header: 'Avg Px',
    width: 100,
    align: 'right',
    render: (o) => o.avg_fill_price ?? '',
  },
  { key: 'status', header: 'Status', width: 130, render: (o) => o.status },
  { key: 'trader_id', header: 'Trader', width: 90, render: (o) => o.trader_id },
];

const ROW_HEIGHT = 22;

/**
 * Order blotter.
 *
 * TODO: filter bar, then applyFilterSort (grid/filterSort.ts) over rows, and
 * useGridKeyboard (grid/useGridKeyboard.ts) for navigation.
 */
export function Blotter({ rows }: { rows: readonly OrderRow[] }) {
  return (
    <VirtualizedTable
      label="Orders"
      columns={COLUMNS}
      rows={rows}
      rowHeight={ROW_HEIGHT}
      getRowKey={(order) => order.id}
    />
  );
}
