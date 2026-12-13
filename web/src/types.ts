// Mirrors the outbound messages in api/app/schemas.py; change both together.

/** Exact decimal as sent by the server. Do not do arithmetic with parseFloat. */
export type DecimalString = string;

export type Side = 'buy' | 'sell';
export type OrderType = 'limit' | 'market';
export type OrderStatus = 'new' | 'partially_filled' | 'filled' | 'cancelled' | 'rejected';

export interface OrderRow {
  id: number;
  client_order_id: string;
  symbol: string;
  trader_id: string;
  side: Side;
  order_type: OrderType;
  quantity: DecimalString;
  filled_quantity: DecimalString;
  limit_price: DecimalString | null;
  avg_fill_price: DecimalString | null;
  status: OrderStatus;
  version: number;
  updated_at: string;
}

export type ServerMessage =
  | { type: 'hello'; protocol: 1 }
  | { type: 'snapshot'; seq: number; orders: OrderRow[] }
  | { type: 'upsert'; seq: number; orders: OrderRow[] };
