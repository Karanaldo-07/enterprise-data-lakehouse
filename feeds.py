"""Deterministic local source systems. All numbers are invented for testing."""

import csv
import json
import sqlite3
import threading
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen


class RateAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/rates":
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(
            json.dumps(
                [
                    [i + 1, z, s, c]
                    for i, (z, s, c) in enumerate(
                        [
                            ("East", "2025-01-01", 8),
                            ("West", "2025-01-01", 10),
                            ("East", "2025-01-16", 12),
                        ]
                    )
                ]
            ).encode()
        )


def ingest(folder, batch):
    folder.mkdir(exist_ok=True, parents=True)
    with sqlite3.connect(":memory:") as reg:
        reg.execute("create table sites(id int primary key,zone text,site text)")
        reg.executemany(
            "insert into sites values(?,?,?)",
            [(i, "East" if i % 2 else "West", f"Site {i}") for i in range(1, 41)],
        )
        if batch == 2:
            reg.execute("update sites set site='Reservoir' where id=1")
        with (folder / "registry.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["meter_id", "zone", "site"])
            writer.writerows(reg.execute("select * from sites"))
    with HTTPServer(("127.0.0.1", 0), RateAPI) as srv:
        th = threading.Thread(target=srv.handle_request, daemon=True)
        th.start()
        with urlopen(f"http://127.0.0.1:{srv.server_port}/rates", timeout=5) as res:
            (folder / "rates.json").write_bytes(res.read())
        th.join(timeout=2)
    days = range(1, 21) if batch == 1 else range(21, 31)
    with (folder / "changes.jsonl").open("w") as f:

        def row(i, j, v):
            print(
                json.dumps(
                    dict(
                        reading_id=i * 100 + j,
                        meter_id=i,
                        day=str(date(2025, 1, 1) + timedelta(days=j - 1)),
                        kwh=v,
                        batch=batch,
                    )
                ),
                file=f,
            )

        for day in days:
            for i in range(1, 41):
                row(i, day, 5 + (i * 13 + day * 7) % 28)
        if batch == 2:
            for i in range(1, 6):
                row(i, 5, 21)
