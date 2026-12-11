"""Execução de migrações somente com DATABASE_URL definido no ambiente."""
from alembic import context
from sqlalchemy import create_engine, pool
from app.storage import Base
from app.core.config import get_settings

config = context.config
target_metadata = Base.metadata
settings = get_settings()
if not settings.database_url:
    raise RuntimeError("Configure DATABASE_URL antes de executar migrations")
url = settings.database_url.get_secret_value()


def do_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata,
                      compare_type=True, render_as_batch=url.startswith("sqlite"))
    with context.begin_transaction():
        context.run_migrations()

if context.is_offline_mode():
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction(): context.run_migrations()
else:
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.connect() as conn: do_migrations(conn)
