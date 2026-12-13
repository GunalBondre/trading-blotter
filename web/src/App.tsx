import { Blotter } from './components/Blotter';
import { Layout } from './components/Layout';
import { useBlotterSocket } from './hooks/useBlotterSocket';
import type { OrderRow, ServerMessage } from './types';

const SOCKET_URL = `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws/blotter`;

const NO_ROWS: readonly OrderRow[] = [];

function handleMessage(_message: ServerMessage): void {
  // TODO: push snapshot/upsert rows into createRafBatcher (lib/rafBatcher.ts),
  // flush into a row store keyed by order id, and resync on a seq gap.
}

export function App() {
  const status = useBlotterSocket(SOCKET_URL, handleMessage);

  return (
    <Layout status={status}>
      <Blotter rows={NO_ROWS} />
    </Layout>
  );
}
