"""Reflect the deployed schema once per database, after migrations.

Alembic owns DDL. Explicit per-schema registries keep research models out of
the default application mapping and do not generate cross-owner joins.
"""

from types import MappingProxyType
from collections.abc import Mapping

from sqlalchemy.engine import Engine
from sqlalchemy.orm import registry


def load_models(engine: Engine, *, research: bool = False) -> Mapping[str, type]:
    """Map each versioned table by SQL name, including composite keys and JSONB."""
    schema = "research" if research else "app"
    mapper = registry()
    mapper.metadata.reflect(bind=engine, schema=schema)
    tables = [t for t in mapper.metadata.tables.values() if t.schema == schema]
    if not tables:
        raise RuntimeError(f"No visible tables in {schema}. Check migrations and role grants.")
    models = {}
    for table in tables:
        name = "".join(word.capitalize() for word in table.name.split("_"))
        model = type(name, (), {"__module__": __name__})
        mapper.map_imperatively(model, table)
        models[table.name] = model
    return MappingProxyType(models)
