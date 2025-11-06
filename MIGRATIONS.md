# Database Migrations

This project uses [Alembic](https://alembic.sqlalchemy.org/) for database migrations. Follow the steps below to manage schema changes.

## Prerequisites

- Activate the project's virtual environment.
- Ensure `DATABASE_URL` is correctly configured in your `.env`.
- Install Alembic if it is not already available: `pip install alembic`.

## Initialize a migration

1. Define or update SQLAlchemy models that inherit from `database.Base`. A simple pattern is to put them in `models.py` (or a `models/` package) next to `database.py`, and import them in `database.py` so Alembic’s autogenerate can see them.
2. Generate a new migration script:

   ```bash
   alembic revision --autogenerate -m "describe your change"
   ```

   Alembic will compare the models' metadata to the current database schema and populate a migration under `migrations/versions/`.
3. Review the generated migration file and adjust it if needed.

## Apply migrations

- Upgrade to the latest schema:

  ```bash
  alembic upgrade head
  ```

- Downgrade one migration:

  ```bash
  alembic downgrade -1
  ```

## Useful commands

- Show current migration head:

  ```bash
  alembic heads
  ```

- List migration history:

  ```bash
  alembic history
  ```

The Alembic configuration pulls the connection string from the `.env` file via `DATABASE_URL`. If the value is missing, Alembic will raise an error before running migrations.

> Tip: Run Alembic commands from the project root so the loader finds `database.py`. The env script also adds the project root to `sys.path`, so commands issued from within the `migrations/` folder still work.
