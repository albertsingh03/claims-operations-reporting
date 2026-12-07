"""Build the SQLite warehouse from invented data. Fixed seed."""
import random, sqlite3, datetime as dt
from pathlib import Path

SERVICES = [("Dental", 3, 0.10, 3), ("Optical", 3, 0.06, 2), ("Hospital", 10, 0.15, 12), ("Physio", 5, 0.08, 4), ("General", 5, 0.18, 4)]
CHANNELS = ["App", "Paper", "Provider direct"]
START = dt.date(2026, 1, 1)
END = dt.date(2026, 6, 30)


def build(db_path, seed=11, n=4000):
    rng = random.Random(seed)
    p = Path(db_path)
    if p.exists():
        p.unlink()
    con = sqlite3.connect(p)
    root = Path(__file__).resolve().parent.parent / "sql"
    con.executescript((root / "schema.sql").read_text())
    days = (END - START).days + 1
    for i in range(days + 40):
        d = START + dt.timedelta(days=i)
        con.execute("INSERT INTO dim_date VALUES (?,?,?,?)", (int(d.strftime("%Y%m%d")), d.isoformat(), d.strftime("%Y-%m"), d.weekday()))
    for k, (s, sla, _, _) in enumerate(SERVICES, 1):
        con.execute("INSERT INTO dim_service VALUES (?,?,?)", (k, s, sla))
    for k, c in enumerate(CHANNELS, 1):
        con.execute("INSERT INTO dim_channel VALUES (?,?)", (k, c))
    for i in range(1, n + 1):
        sk = rng.choices(range(1, 6), weights=[30, 15, 10, 15, 30])[0]
        _, sla, rework_p, mean_days = SERVICES[sk - 1]
        ck = rng.choices(range(1, 4), weights=[55, 15, 30])[0]
        recv = START + dt.timedelta(days=rng.randrange(days))
        reworked = int(rng.random() < rework_p * (2 if ck == 2 else 1))
        take = max(0, round(rng.expovariate(1 / mean_days))) + (3 if reworked else 0) + (2 if ck == 2 else 0)
        close = recv + dt.timedelta(days=take)
        open_claim = close > END
        amount = int(rng.lognormvariate(4.5, 0.9) * 100) + 100
        con.execute("INSERT INTO fact_claim VALUES (?,?,?,?,?,?,?,?)",
                    (f"C{i:05d}", int(recv.strftime("%Y%m%d")), None if open_claim else int(close.strftime("%Y%m%d")),
                     sk, ck, amount, reworked, None if open_claim else take))
    con.executescript((root / "views.sql").read_text())
    con.commit()
    return con
