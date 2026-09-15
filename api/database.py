"""
RAFF AUTH - Database setup (SQLAlchemy Async)
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from config import settings

engine = create_async_engine(settings.database_url, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    # Import models to register
    import api.models  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Task 1 & 6: ensure new columns exist for existing SQLite DBs (create_all doesn't add cols to existing tables)
        def _add_missing_columns(sync_conn):
            import sqlalchemy as sa
            # Check users table for expires_at, status
            try:
                res = sync_conn.execute(sa.text("PRAGMA table_info(users)"))
                cols = [row[1] for row in res.fetchall()]
                if "expires_at" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE users ADD COLUMN expires_at DATETIME"))
                    print("[RAFF AUTH] Added users.expires_at column (Task 1)")
                if "status" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE users ADD COLUMN status VARCHAR(16) DEFAULT 'active'"))
                    print("[RAFF AUTH] Added users.status column (Task 1)")
            except Exception as e:
                print(f"[RAFF AUTH] users column check failed: {e}")
            try:
                res = sync_conn.execute(sa.text("PRAGMA table_info(applications)"))
                cols = [row[1] for row in res.fetchall()]
                if "version" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE applications ADD COLUMN version VARCHAR(32) DEFAULT '1.0'"))
                    print("[RAFF AUTH] Added applications.version column (Task 6)")
                if "paused" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE applications ADD COLUMN paused BOOLEAN DEFAULT 0"))
                    print("[RAFF AUTH] Added applications.paused column (Phase1)")
                if "pause_message" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE applications ADD COLUMN pause_message VARCHAR(255) DEFAULT 'Application is currently under maintenance.'"))
                    print("[RAFF AUTH] Added applications.pause_message column")
                if "download_link" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE applications ADD COLUMN download_link VARCHAR(512) DEFAULT ''"))
                    print("[RAFF AUTH] Added applications.download_link column")
                if "app_hash" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE applications ADD COLUMN app_hash VARCHAR(64) DEFAULT ''"))
                    print("[RAFF AUTH] Added applications.app_hash column")
                if "hwid_lock" not in cols:
                    sync_conn.execute(sa.text("ALTER TABLE applications ADD COLUMN hwid_lock BOOLEAN DEFAULT 1"))
                    print("[RAFF AUTH] Added applications.hwid_lock column")
            except Exception as e:
                print(f"[RAFF AUTH] applications column check failed: {e}")
            try:
                res = sync_conn.execute(sa.text("PRAGMA table_info(subscriptions)"))
                cols = [row[1] for row in res.fetchall()]
                # level default already handled, but ensure column exists (it does)
            except: pass
        try:
            await conn.run_sync(_add_missing_columns)
        except Exception as e:
            print(f"[RAFF AUTH] init_db column add failed: {e}")
