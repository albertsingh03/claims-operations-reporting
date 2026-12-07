-- KPI definitions live here, one view each, so the dashboard and the tests read the same logic.
CREATE VIEW v_claims AS
SELECT f.claim_id, r.month AS received_month, s.service, s.sla_days, c.channel,
       f.amount_cents, f.reworked, f.days_to_close, f.closed_key
FROM fact_claim f
JOIN dim_date r ON r.date_key = f.received_key
JOIN dim_service s ON s.service_key = f.service_key
JOIN dim_channel c ON c.channel_key = f.channel_key;

-- Volume received per month.
CREATE VIEW kpi_volume AS
SELECT received_month AS month, COUNT(*) AS claims FROM v_claims GROUP BY received_month;

-- Closed claims only. Share closed within the service's SLA days. Open claims are excluded, not counted as failures.
CREATE VIEW kpi_sla AS
SELECT received_month AS month, service,
       COUNT(*) AS closed_claims,
       ROUND(100.0 * SUM(days_to_close <= sla_days) / COUNT(*), 1) AS pct_within_sla,
       ROUND(AVG(days_to_close), 1) AS avg_days
FROM v_claims WHERE closed_key IS NOT NULL GROUP BY received_month, service;

-- Share of claims touched again after first processing.
CREATE VIEW kpi_rework AS
SELECT received_month AS month, ROUND(100.0 * SUM(reworked) / COUNT(*), 1) AS rework_pct
FROM v_claims GROUP BY received_month;

-- Claims still open, by service.
CREATE VIEW kpi_backlog AS
SELECT service, COUNT(*) AS open_claims FROM v_claims WHERE closed_key IS NULL GROUP BY service;

-- Dollar value of claims received per month, in dollars.
CREATE VIEW kpi_value AS
SELECT received_month AS month, ROUND(SUM(amount_cents) / 100.0, 2) AS total_dollars FROM v_claims GROUP BY received_month;

-- Same measure across all months, by service (computed from claim rows, not by averaging monthly percentages).
CREATE VIEW kpi_sla_service AS
SELECT service, COUNT(*) AS closed_claims,
       ROUND(100.0 * SUM(days_to_close <= sla_days) / COUNT(*), 1) AS pct_within_sla
FROM v_claims WHERE closed_key IS NOT NULL GROUP BY service;
