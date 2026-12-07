"""Render a one-page HTML dashboard from the KPI views."""
import html, sys
sys.path.insert(0, "src")
from build import build
from pathlib import Path


def bars(rows, fmt="{:.0f}"):
    m = max(v for _, v in rows) or 1
    out = []
    for label, v in rows:
        out.append(f'<div class=r><span class=l>{html.escape(str(label))}</span><span class=b style="width:{v / m * 55:.1f}%"></span><span class=v>{fmt.format(v)}</span></div>')
    return "".join(out)


def render(con):
    q = lambda s: con.execute(s).fetchall()
    vol = q("SELECT month, claims FROM kpi_volume ORDER BY month")
    rw = q("SELECT month, rework_pct FROM kpi_rework ORDER BY month")
    sla = q("SELECT service, pct_within_sla, closed_claims FROM kpi_sla_service ORDER BY 2")
    back = q("SELECT service, open_claims FROM kpi_backlog ORDER BY 2 DESC")
    checks = q((Path("sql/quality_checks.sql")).read_text())
    status = "all passed" if all(f == 0 for _, f in checks) else "failures found"
    return f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Claims operations (synthetic data)</title>
<style>body{{font:15px system-ui;max-width:820px;margin:24px auto;padding:0 16px;color:#1b1f24}}
.r{{display:flex;align-items:center;gap:8px;margin:4px 0}}.l{{width:110px}}.b{{height:14px;background:#2f6f9f;border-radius:3px}}.v{{color:#555}}
h2{{margin-top:28px}}.note{{color:#555;font-size:13px}}</style>
<h1>Claims operations</h1><p class=note>Invented data, Jan to Jun 2026. KPI definitions are in sql/views.sql.</p>
<h2>Claims received per month</h2>{bars(vol)}
<h2>Closed within SLA, by service (%)</h2>{bars([(a, b) for a, b, _ in sla], "{:.1f}")}
<p class=note>Open claims are excluded from this measure; see the backlog below.</p>
<h2>Rework rate per month (%)</h2>{bars(rw, "{:.1f}")}
<h2>Open claims (backlog)</h2>{bars(back)}
<h2>Data quality</h2><p>{len(checks)} checks, {status}.</p>"""


if __name__ == "__main__":
    con = build("output/claims.db")
    Path("output/dashboard.html").write_text(render(con))
    print("built")
