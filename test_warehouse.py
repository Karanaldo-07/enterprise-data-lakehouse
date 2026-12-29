import json

import duckdb
import pytest
from fastapi.testclient import TestClient

import pipeline as p
from app import app


def test_sequence(tmp_path, monkeypatch):
    monkeypatch.setattr(p, "CACHE", tmp_path)
    with duckdb.connect() as c:
        with pytest.raises(ValueError):
            p.load(c, 2)
        assert p.load(c, 1) and not p.load(c, 1)
        assert c.execute("select count(*) from readings").fetchone()[0] == 800
        assert p.load(c, 2)
        assert (
            c.execute(
                "select count(*) from readings where batch=2 and day='2025-01-05' and kwh=21"
            ).fetchone()[0]
            == 5
        )


def test_rollback(tmp_path, monkeypatch):
    monkeypatch.setattr(p, "CACHE", tmp_path)
    gen = p.ingest

    def broken(base, b):
        gen(base, b)
        f = base / "changes.jsonl"
        f.write_text(f.read_text() * 2)

    monkeypatch.setattr(p, "ingest", broken)
    with duckdb.connect() as c:
        with pytest.raises(ValueError):
            p.load(c, 1)
        assert not c.execute("select * from imports").fetchall()


def test_history():
    with duckdb.connect(str(p.DB), read_only=True) as c:
        assert c.execute(
            "select site from dim_meter where meter_key=10001"
        ).fetchone() == ("Reservoir",)
        assert c.execute(
            "select charge_cents from fact_usage where reading_id=105"
        ).fetchone() == (168,)
        assert c.execute(
            "select cents from fact_usage join dim_tariff using(tariff_key) where reading_id=116"
        ).fetchone() == (12,)
        assert c.execute(
            "select count(*) from read_parquet('.cache/gold/fact_usage.parquet')"
        ).fetchone() == (1200,)


def test_model():
    model = json.loads((p.ROOT / "powerbi/model.bim").read_text())["model"]
    assert len(model["relationships"]) == 3
    with duckdb.connect(str(p.DB), read_only=True) as c:
        for table in model["tables"]:
            assert [x["name"] for x in table["columns"]] == [
                x[0] for x in c.execute("describe " + table["name"]).fetchall()
            ]


def test_totals():
    r = TestClient(app).get("/report").json()
    assert (r["facts"], r["kwh"], r["cents"]) == (1200, 22382, 223832)
    assert sum(x[3] for x in r["daily"]) == r["cents"]
