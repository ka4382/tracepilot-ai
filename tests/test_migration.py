from sqlalchemy import inspect, text

from backend import db


def test_repeatable_schema_and_existing_data(tmp_path):
    e = db.connect("sqlite:///" + str(tmp_path / "legacy.db"))
    db.meta.create_all(e)
    with e.begin() as c:
        c.execute(
            db.incidents.insert().values(
                id="old", created=db.now(), title="Old snapshot", service="booking", payload={}
            )
        )
    db.migrate(e)
    db.migrate(e)
    with e.connect() as conn:
        assert conn.scalar(text("select version_num from alembic_version")) == "v002"
        assert conn.scalar(text("select title from incidents")) == "Old snapshot"
    assert inspect(e).get_foreign_keys("events")[0]["referred_table"] == "investigations"
    e.dispose()
