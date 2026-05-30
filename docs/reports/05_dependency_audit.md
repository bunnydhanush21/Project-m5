# Dependency Audit

## Removals Needed
- `MetaTrader5`: Windows-only library. Must be removed.
- `hyperliquid-python-sdk`: If Perps mode is being deprecated in favor of pure cTrader, this can be removed.
- `eth-account`: Crypto/Perps dependency. Can be removed if pure cTrader.

## Additions Needed
- `mlx` and `mlx-lm`: For Apple Silicon local inference.
- `psycopg2-binary` or `asyncpg`: If we migrate SQLite to a robust PostgreSQL setup (optional, but good for scale).

## Version Bumps
- Ensure `numba` and `scikit-learn` are optimized for ARM64.
