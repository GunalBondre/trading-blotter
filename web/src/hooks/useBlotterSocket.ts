import { useEffect, useRef, useState } from 'react';

import type { ServerMessage } from '../types';

export type ConnectionStatus = 'connecting' | 'open' | 'closed';

/**
 * Stub client: one connection, no retry.
 *
 * TODO: reconnect with jittered exponential backoff, detect silent death with a
 * heartbeat, and resubscribe for a fresh snapshot. A stale blotter must never
 * look live.
 */
export function useBlotterSocket(
  url: string,
  onMessage: (message: ServerMessage) => void,
): ConnectionStatus {
  const [status, setStatus] = useState<ConnectionStatus>('connecting');

  // Held in a ref so a new callback identity does not reopen the socket.
  const onMessageRef = useRef(onMessage);
  useEffect(() => {
    onMessageRef.current = onMessage;
  }, [onMessage]);

  useEffect(() => {
    const socket = new WebSocket(url);
    let disposed = false;

    socket.onopen = () => {
      if (!disposed) setStatus('open');
    };
    socket.onclose = () => {
      if (!disposed) setStatus('closed');
    };
    socket.onmessage = (event: MessageEvent<string>) => {
      // The server is ours and in the same repo, so the shape is trusted.
      if (!disposed) onMessageRef.current(JSON.parse(event.data) as ServerMessage);
    };

    return () => {
      disposed = true;
      socket.close();
    };
  }, [url]);

  return status;
}
