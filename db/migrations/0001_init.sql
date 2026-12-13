-- Core blotter schema: instruments, orders, fills.
--
-- Conventions
--   * Prices and quantities are NUMERIC, never float.
--   * All timestamps are TIMESTAMPTZ.
--   * CHECK constraints are the last line of defence. They do not implement the
--     order state machine (see api/app/domain/order_state.py); they only make
--     impossible rows unrepresentable.
--   * Applied migrations are immutable. To change the schema, add a new file.

CREATE TYPE order_side   AS ENUM ('buy', 'sell');
CREATE TYPE order_type   AS ENUM ('limit', 'market');
CREATE TYPE order_status AS ENUM ('new', 'partially_filled', 'filled', 'cancelled', 'rejected');

----------------------------------------------------------------------------
-- instruments
----------------------------------------------------------------------------
CREATE TABLE instruments (
    id          INTEGER       GENERATED ALWAYS AS IDENTITY,
    symbol      TEXT          NOT NULL,
    name        TEXT          NOT NULL,
    currency    CHAR(3)       NOT NULL,
    tick_size   NUMERIC(20,8) NOT NULL,
    lot_size    NUMERIC(20,8) NOT NULL DEFAULT 1,
    -- Contract multiplier: 1 for cash equities, e.g. 50 for an ES future.
    multiplier  NUMERIC(20,8) NOT NULL DEFAULT 1,
    is_active   BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ   NOT NULL DEFAULT now(),

    CONSTRAINT instruments_pkey PRIMARY KEY (id),
    -- Index (implicit, unique): symbol -> id lookup on every inbound order.
    CONSTRAINT instruments_symbol_key UNIQUE (symbol),

    CONSTRAINT instruments_symbol_format CHECK (symbol ~ '^[A-Z0-9._/-]{1,32}$'),
    CONSTRAINT instruments_currency_format CHECK (currency ~ '^[A-Z]{3}$'),
    CONSTRAINT instruments_sizes_positive
        CHECK (tick_size > 0 AND lot_size > 0 AND multiplier > 0)
);

----------------------------------------------------------------------------
-- orders
----------------------------------------------------------------------------
CREATE TABLE orders (
    id               BIGINT        GENERATED ALWAYS AS IDENTITY,
    client_order_id  TEXT          NOT NULL,
    instrument_id    INTEGER       NOT NULL,
    trader_id        TEXT          NOT NULL,
    side             order_side    NOT NULL,
    order_type       order_type    NOT NULL,
    quantity         NUMERIC(20,8) NOT NULL,
    -- NULL for market orders. May be negative (spreads, some futures).
    limit_price      NUMERIC(20,8),
    filled_quantity  NUMERIC(20,8) NOT NULL DEFAULT 0,
    status           order_status  NOT NULL DEFAULT 'new',
    reject_reason    TEXT,
    -- Bumped by the writer on every transition. Lets clients discard stale
    -- updates and lets writers do optimistic concurrency.
    version          BIGINT        NOT NULL DEFAULT 1,
    created_at       TIMESTAMPTZ   NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ   NOT NULL DEFAULT now(),

    -- Index (implicit, unique): point lookups and row locks by order id.
    CONSTRAINT orders_pkey PRIMARY KEY (id),
    -- Index (implicit, unique): makes order submission idempotent and resolves
    -- the client_order_id carried by inbound fills.
    CONSTRAINT orders_client_order_id_key UNIQUE (client_order_id),
    -- Index (implicit, unique): exists only as the target of the composite FK
    -- on fills, so a fill cannot disagree with its order on instrument or side.
    CONSTRAINT orders_id_instrument_side_key UNIQUE (id, instrument_id, side),

    CONSTRAINT orders_instrument_fkey
        FOREIGN KEY (instrument_id) REFERENCES instruments (id),

    CONSTRAINT orders_quantity_positive CHECK (quantity > 0),
    CONSTRAINT orders_filled_quantity_range
        CHECK (filled_quantity >= 0 AND filled_quantity <= quantity),
    CONSTRAINT orders_limit_price_matches_type
        CHECK ((order_type = 'limit') = (limit_price IS NOT NULL)),
    CONSTRAINT orders_status_matches_filled CHECK (
        CASE status
            WHEN 'new'              THEN filled_quantity = 0
            WHEN 'partially_filled' THEN filled_quantity > 0 AND filled_quantity < quantity
            WHEN 'filled'           THEN filled_quantity = quantity
            WHEN 'cancelled'        THEN filled_quantity < quantity
            WHEN 'rejected'         THEN filled_quantity = 0
        END
    )
);

-- Index: initial blotter snapshot, "most recently changed N orders", with id as
-- a tiebreaker so keyset pagination is stable.
CREATE INDEX orders_updated_at_idx ON orders (updated_at DESC, id DESC);

-- Index: working orders only. Partial, so it stays small however large the
-- history grows; serves "open orders" and "open orders for this instrument".
CREATE INDEX orders_open_idx ON orders (instrument_id, updated_at DESC)
    WHERE status IN ('new', 'partially_filled');

-- Index: per-instrument order history, and FK support for instruments.
CREATE INDEX orders_instrument_created_idx ON orders (instrument_id, created_at DESC);

-- Index: a trader's own blotter, newest first.
CREATE INDEX orders_trader_created_idx ON orders (trader_id, created_at DESC);

CREATE FUNCTION set_updated_at() RETURNS trigger
    LANGUAGE plpgsql AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END;
$$;

CREATE TRIGGER orders_set_updated_at
    BEFORE UPDATE ON orders
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

----------------------------------------------------------------------------
-- fills (append-only)
----------------------------------------------------------------------------
CREATE TABLE fills (
    id             BIGINT        GENERATED ALWAYS AS IDENTITY,
    venue          TEXT          NOT NULL,
    -- Execution id assigned by the venue; unique only within that venue.
    exec_id        TEXT          NOT NULL,
    order_id       BIGINT        NOT NULL,
    -- instrument_id and side are copied from the order so position queries need
    -- no join. The composite FK below keeps the copies honest.
    instrument_id  INTEGER       NOT NULL,
    side           order_side    NOT NULL,
    quantity       NUMERIC(20,8) NOT NULL,
    price          NUMERIC(20,8) NOT NULL,
    executed_at    TIMESTAMPTZ   NOT NULL,
    received_at    TIMESTAMPTZ   NOT NULL DEFAULT now(),

    -- Index (implicit, unique): fill lookup by id.
    CONSTRAINT fills_pkey PRIMARY KEY (id),
    -- Index (implicit, unique): the idempotency key. A retried execution report
    -- cannot be inserted twice, even by concurrent writers.
    CONSTRAINT fills_venue_exec_id_key UNIQUE (venue, exec_id),

    CONSTRAINT fills_order_fkey
        FOREIGN KEY (order_id, instrument_id, side)
        REFERENCES orders (id, instrument_id, side),

    CONSTRAINT fills_quantity_positive CHECK (quantity > 0)
);

-- Index: all fills for one order in execution order (drill-down, reconciling
-- orders.filled_quantity), and FK support for orders.
CREATE INDEX fills_order_idx ON fills (order_id, executed_at);

-- Index: replaying one instrument's fills in a deterministic order to rebuild
-- position and P&L.
CREATE INDEX fills_instrument_executed_idx ON fills (instrument_id, executed_at, id);

-- Index: the firm-wide trade tape, newest first.
CREATE INDEX fills_executed_at_idx ON fills (executed_at DESC, id DESC);
