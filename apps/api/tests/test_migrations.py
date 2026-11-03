from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Engine, inspect

from api.db.base import Base
from tests.conftest import TEST_DATABASE_URL, alembic_config

EXPECTED_TABLES = {
    "nodes",
    "edges",
    "works",
    "passages",
    "users",
    "user_starting_points",
    "user_preferences",
    "user_node_states",
    "user_edges",
    "commonplace_entries",
}


def test_upgrade_creates_every_table(engine: Engine):
    assert EXPECTED_TABLES <= set(inspect(engine).get_table_names())


def test_models_match_migrations(engine: Engine):
    # If this fails, a model changed without a migration: run `alembic revision --autogenerate`.
    with engine.connect() as connection:
        diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)
    assert diff == []


def test_downgrade_and_upgrade_round_trip(engine: Engine):
    config = alembic_config(TEST_DATABASE_URL)
    command.downgrade(config, "base")
    assert not EXPECTED_TABLES & set(inspect(engine).get_table_names())
    command.upgrade(config, "head")
    assert EXPECTED_TABLES <= set(inspect(engine).get_table_names())
