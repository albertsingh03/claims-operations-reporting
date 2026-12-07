-- Each check returns a count of offending rows. Zero is a pass.
SELECT 'duplicate_claim_ids' AS check_name, COUNT(*) - COUNT(DISTINCT claim_id) AS failures FROM fact_claim
UNION ALL SELECT 'negative_or_zero_amount', COUNT(*) FROM fact_claim WHERE amount_cents <= 0
UNION ALL SELECT 'closed_before_received', COUNT(*) FROM fact_claim f
  WHERE f.closed_key IS NOT NULL AND f.closed_key < f.received_key
UNION ALL SELECT 'days_to_close_mismatch', COUNT(*) FROM fact_claim f
  JOIN dim_date a ON a.date_key = f.received_key JOIN dim_date b ON b.date_key = f.closed_key
  WHERE julianday(b.date) - julianday(a.date) <> f.days_to_close
UNION ALL SELECT 'closed_without_days', COUNT(*) FROM fact_claim WHERE closed_key IS NOT NULL AND days_to_close IS NULL
UNION ALL SELECT 'orphan_service', COUNT(*) FROM fact_claim WHERE service_key NOT IN (SELECT service_key FROM dim_service);
