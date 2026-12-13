-- Dev reference data. Idempotent: safe to run on every start.
-- Keep symbols in sync with api/app/devtools/fake_feed.py.
INSERT INTO instruments (symbol, name, currency, tick_size, lot_size, multiplier)
VALUES
    ('AAPL', 'Apple Inc.',                  'USD', 0.01, 1, 1),
    ('MSFT', 'Microsoft Corp.',             'USD', 0.01, 1, 1),
    ('NVDA', 'NVIDIA Corp.',                'USD', 0.01, 1, 1),
    ('SPY',  'SPDR S&P 500 ETF Trust',      'USD', 0.01, 1, 1),
    ('QQQ',  'Invesco QQQ Trust',           'USD', 0.01, 1, 1),
    ('ESH7', 'E-mini S&P 500 Mar 2027',     'USD', 0.25, 1, 50)
ON CONFLICT (symbol) DO NOTHING;
