"""Apply db/migrations/*.sql in filename order, then db/seeds/*.sql.

Each migration runs once, in its own transaction, and is recorded with a
checksum so that editing an applied file fails loudly. Seeds must be idempotent
and run every time.

Usage: python -m app.migrate
"""

import asyncio
import hashlib
import logging
from pathlib import Path

import asyncpg

from app.config import Settings, get_settings

log = logging.getLogger("migrate")

# Arbitrary constant; serialises concurrent migrators.
_ADVISORY_LOCK_KEY = 7_240_001


def _sql_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        raise FileNotFoundError(f"SQL directory not found: {directory}")
    return sorted(directory.glob("*.sql"))


async def migrate(settings: Settings) -> None:
    migrations = _sql_files(settings.migrations_dir)
    seeds = _sql_files(settings.seeds_dir)

    conn = await asyncpg.connect(settings.database_url)
    try:
        await conn.execute("SELECT pg_advisory_lock($1)", _ADVISORY_LOCK_KEY)
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename    TEXT        PRIMARY KEY,
                checksum    TEXT        NOT NULL,
                applied_at  TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
        applied = {
            row["filename"]: row["checksum"]
            for row in await conn.fetch("SELECT filename, checksum FROM schema_migrations")
        }

        for path in migrations:
            sql = path.read_text()
            checksum = hashlib.sha256(sql.encode()).hexdigest()
            if path.name in applied:
                if applied[path.name] != checksum:
                    raise RuntimeError(f"{path.name} was modified after being applied")
                continue
            async with conn.transaction():
                await conn.execute(sql)
                await conn.execute(
                    "INSERT INTO schema_migrations (filename, checksum) VALUES ($1, $2)",
                    path.name,
                    checksum,
                )
            log.info("applied %s", path.name)

        for path in seeds:
            async with conn.transaction():
                await conn.execute(path.read_text())
            log.info("seeded %s", path.name)
    finally:
        # Closing the session also releases the advisory lock.
        await conn.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    asyncio.run(migrate(get_settings()))


if __name__ == "__main__":
    main()
