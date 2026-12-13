import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';

import { Blotter } from './Blotter';

test('renders column headers and the empty state', () => {
  render(<Blotter rows={[]} />);

  expect(screen.getByRole('columnheader', { name: 'Symbol' })).toBeDefined();
  expect(screen.getByText('No orders')).toBeDefined();
});
