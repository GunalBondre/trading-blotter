import type { ReactNode } from 'react';

import type { ConnectionStatus } from '../hooks/useBlotterSocket';

export function Layout({ status, children }: { status: ConnectionStatus; children: ReactNode }) {
  return (
    <div className="layout">
      <header className="topbar">
        <h1>BLOTTER</h1>
        <span className={`status status-${status}`} role="status">
          {status}
        </span>
      </header>
      <main>{children}</main>
    </div>
  );
}
