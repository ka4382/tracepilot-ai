from alembic import context

from backend import db


def migrate(connection):
    context.configure(connection=connection, target_metadata=db.meta)
    with context.begin_transaction():
        context.run_migrations()


if "connection" in context.config.attributes:
    migrate(context.config.attributes["connection"])
else:
    engine = db.connect()
    with engine.begin() as conn:
        migrate(conn)
    engine.dispose()
