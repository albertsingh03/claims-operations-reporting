CREATE TABLE dim_date (date_key INTEGER PRIMARY KEY, date TEXT NOT NULL, month TEXT NOT NULL, weekday INTEGER NOT NULL);
CREATE TABLE dim_service (service_key INTEGER PRIMARY KEY, service TEXT NOT NULL, sla_days INTEGER NOT NULL);
CREATE TABLE dim_channel (channel_key INTEGER PRIMARY KEY, channel TEXT NOT NULL);
CREATE TABLE fact_claim (
  claim_id TEXT PRIMARY KEY,
  received_key INTEGER NOT NULL REFERENCES dim_date(date_key),
  closed_key INTEGER REFERENCES dim_date(date_key),
  service_key INTEGER NOT NULL REFERENCES dim_service(service_key),
  channel_key INTEGER NOT NULL REFERENCES dim_channel(channel_key),
  amount_cents INTEGER NOT NULL,
  reworked INTEGER NOT NULL CHECK (reworked IN (0,1)),
  days_to_close INTEGER
);
