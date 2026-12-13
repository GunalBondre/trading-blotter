import type { KeyboardEvent } from 'react';

export interface GridKeyboardOptions {
  /** Order ids in current display order. */
  rowIds: readonly number[];
  /** Rows per PageUp / PageDown. */
  pageSize: number;
  onActivate: (rowId: number) => void;
  /** Keep the active row in view. */
  scrollToIndex: (index: number) => void;
}

export interface GridKeyboardState {
  /** Tracked by id, not index, so the cursor stays on its order as rows move. */
  activeRowId: number | null;
  onKeyDown: (event: KeyboardEvent<HTMLElement>) => void;
}

/**
 * Arrows / j / k move, PageUp, PageDown, Home, End jump, Enter activates,
 * Escape clears.
 *
 * TODO: implement.
 */
export function useGridKeyboard(_options: GridKeyboardOptions): GridKeyboardState {
  throw new Error('TODO: useGridKeyboard');
}
