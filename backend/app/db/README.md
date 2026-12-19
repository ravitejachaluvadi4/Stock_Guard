# Database layer

- `base.py` defines the SQLAlchemy declarative base inherited by ORM models.
- `session.py` creates the SQLAlchemy engine and session factory from application settings.
- `get_db()` provides a request-scoped session and closes it even when request handling fails.

Creating the engine does not immediately open a database connection. A connection is checked out when a session performs database work.

Do not call `Base.metadata.create_all()` in application startup. Schema changes will be managed through Alembic migrations.
