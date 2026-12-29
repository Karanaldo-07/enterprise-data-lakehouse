"""Two incremental loads. Restart after failure by replaying from the batch ledger."""

import json
import logging
import os
import subprocess
import sys
from pathlib import Path

import duckdb

from feeds import ingest

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache"
DB = CACHE / "utility.duckdb"


def load(c, b):
    if b not in (1, 2):
        raise ValueError("unknown batch")
    c.execute("create table if not exists imports(batch integer primary key)")
    last = c.execute("select coalesce(max(batch),0) from imports").fetchone()[0]
    if b <= last:
        return False
    if b != last + 1:
        raise ValueError("out of sequence")
    base = CACHE / "bronze" / str(b)
    ingest(base, b)
    c.execute("begin")
    try:
        c.execute(
            "create or replace temp table delta as select * from read_json_auto(?)",
            [str(base / "changes.jsonl")],
        )
        if c.execute(
            "select count(*)!=count(distinct reading_id) or count(*) filter(where kwh is null or kwh<0 or day is null or batch is distinct from ? or meter_id is null or meter_id not between 1 and 40 or reading_id<>meter_id*100+dayofmonth(day))>0 from delta",
            [b],
        ).fetchone()[0]:
            raise ValueError("bad change")
        c.execute(
            "create or replace table meter as select meter_id,trim(zone) as zone,trim(site) as site from read_csv_auto(?)",
            [str(base / "registry.csv")],
        )
        c.execute(
            "create table if not exists rates(rate_id int primary key,zone varchar,starts date,cents int,unique(zone,starts))"
        )
        c.executemany(
            "insert into rates values(?,?,?,?) on conflict do nothing",
            json.loads((base / "rates.json").read_text()),
        )
        c.execute(
            "create table if not exists readings(reading_id bigint primary key,meter_id bigint,day date,kwh bigint,batch int)"
        )
        c.execute(
            "insert or replace into readings select reading_id,meter_id,day,kwh,batch from delta"
        )
        c.execute("insert into imports values(?)", [b])
        c.commit()
    except Exception:
        c.rollback()
        raise
    return True


def export(c, name, layer):
    folder = CACHE / layer
    folder.mkdir(exist_ok=True)
    c.execute(
        f"copy {name} to ? (format parquet,compression zstd)",
        [str(folder / (name + ".parquet"))],
    )
    if layer == "gold":
        c.execute(
            f"copy {name} to ? (format csv,header)", [str(folder / (name + ".csv"))]
        )


def build():
    CACHE.mkdir(exist_ok=True)
    exe = Path(sys.executable).with_name("dbt.exe" if os.name == "nt" else "dbt")
    for b in [1, 2]:
        with duckdb.connect(str(DB)) as c:
            logging.info("Batch %s changed=%s", b, load(c, b))
            for t in ["meter", "rates", "readings"]:
                export(c, t, "silver")
        subprocess.run(
            [exe, "build", "--profiles-dir", ".", "--no-use-colors"],
            cwd=ROOT,
            check=True,
            env=dict(os.environ, DBT_SEND_ANONYMOUS_USAGE_STATS="false"),
        )
    with duckdb.connect(str(DB)) as c:
        for t in ["dim_meter", "dim_day", "dim_tariff", "fact_usage", "daily"]:
            export(c, t, "gold")
        daily = c.execute(
            "select zone,service_day::varchar,kwh,cents,delta,peak_rank from daily order by 2,1"
        ).fetchall()
        totals = c.execute(
            "select count(*),sum(kwh),sum(charge_cents),count(*) filter(where batch=2) from fact_usage"
        ).fetchone()
        assert totals[0] == 1200 and totals[-1] == 405
        plan = c.execute(
            "explain analyze select sum(charge_cents) from fact_usage where day_key>=20250121"
        ).fetchone()[1]
        (CACHE / "plan.txt").write_text(plan, encoding="utf8")
    result = dict(
        facts=totals[0],
        kwh=totals[1],
        cents=totals[2],
        last_batch=totals[3],
        daily=daily,
    )
    (ROOT / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    logging.info("Fact count, usage, cents and changes %s", totals)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build()
