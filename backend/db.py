"""Versioned relational storage for incident snapshots and investigation checkpoints."""

import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Column,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
    event,
)
from sqlalchemy.pool import StaticPool

meta = MetaData()
incidents = Table(
    "incidents",
    meta,
    Column("id", String(40), primary_key=True),
    Column("created", String(40), nullable=False, index=True),
    Column("title", Text, nullable=False),
    Column("service", String(40), nullable=False),
    Column("payload", JSON, nullable=False),
)
runs = Table(
    "investigations",
    meta,
    Column("id", String(40), primary_key=True),
    Column("incident_id", ForeignKey("incidents.id"), nullable=False, unique=True),
    Column("status", String(32), nullable=False, index=True),
    Column("version", Integer, nullable=False),
    Column("state", JSON, nullable=False),
    Column("created", String(40), nullable=False),
)
events = Table(
    "events",
    meta,
    Column("run_id", ForeignKey("investigations.id"), primary_key=True),
    Column("seq", Integer, primary_key=True),
    Column("at", String(40), nullable=False),
    Column("step", String(80), nullable=False),
    Column("detail", Text, nullable=False),
)


def now():
    return datetime.now(UTC).isoformat()


def uid():
    return str(uuid4())


def connect(url=None):
    url = url or os.getenv("TRACEPILOT_DB", "sqlite:///.runtime/tracepilot.db")
    if url == "sqlite:///.runtime/tracepilot.db":
        Path(".runtime").mkdir(exist_ok=True)
    kwargs: dict = {}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False, "timeout": 20}
        if url.endswith(":memory:"):
            kwargs["poolclass"] = StaticPool
    engine = create_engine(url, **kwargs)
    if url.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def configure(connection, record):
            connection.execute("PRAGMA foreign_keys=ON")
            connection.execute("PRAGMA journal_mode=WAL")

    return engine


def migrate(engine):
    from alembic import command
    from alembic.config import Config

    from backend.catalog import ROOT

    config = Config(str(ROOT / "alembic.ini"))
    with engine.begin() as conn:
        config.attributes["connection"] = conn
        command.upgrade(config, "head")
