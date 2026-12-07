import sqlite3, sys, unittest
from pathlib import Path
sys.path.insert(0, "src")
from build import build

ROOT = Path(__file__).resolve().parent.parent


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = build(":memory:".replace(":memory:", "/tmp/claims_test.db"))

    def one(self, sql):
        return self.con.execute(sql).fetchone()[0]

    def test_quality_checks_pass(self):
        for name, fails in self.con.execute((ROOT / "sql/quality_checks.sql").read_text()):
            self.assertEqual(fails, 0, name)

    def test_volume_ties_to_fact_rows(self):
        self.assertEqual(self.one("SELECT SUM(claims) FROM kpi_volume"), self.one("SELECT COUNT(*) FROM fact_claim"))

    def test_value_ties_to_fact_rows(self):
        self.assertAlmostEqual(self.one("SELECT SUM(total_dollars) FROM kpi_value"), self.one("SELECT SUM(amount_cents)/100.0 FROM fact_claim"), places=0)

    def test_open_plus_closed_equals_total(self):
        closed = self.one("SELECT SUM(closed_claims) FROM kpi_sla")
        open_ = self.one("SELECT SUM(open_claims) FROM kpi_backlog")
        self.assertEqual(closed + open_, self.one("SELECT COUNT(*) FROM fact_claim"))

    def test_sla_is_a_percentage(self):
        for (v,) in self.con.execute("SELECT pct_within_sla FROM kpi_sla"):
            self.assertTrue(0 <= v <= 100)

    def test_service_sla_matches_hand_count(self):
        for service, pct in self.con.execute("SELECT service, pct_within_sla FROM kpi_sla_service"):
            hit, n = self.con.execute("""SELECT SUM(days_to_close <= sla_days), COUNT(*) FROM v_claims
                WHERE service = ? AND closed_key IS NOT NULL""", (service,)).fetchone()
            self.assertAlmostEqual(pct, round(100.0 * hit / n, 1), places=1)

    def test_quality_check_catches_a_bad_row(self):
        self.con.execute("UPDATE fact_claim SET amount_cents = -5 WHERE claim_id = 'C00001'")
        bad = dict(self.con.execute((ROOT / "sql/quality_checks.sql").read_text()).fetchall())
        self.assertGreaterEqual(bad["negative_or_zero_amount"], 1)
        self.con.rollback()

    def test_deterministic(self):
        a = build("/tmp/c1.db").execute("SELECT SUM(amount_cents) FROM fact_claim").fetchone()
        b = build("/tmp/c2.db").execute("SELECT SUM(amount_cents) FROM fact_claim").fetchone()
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
