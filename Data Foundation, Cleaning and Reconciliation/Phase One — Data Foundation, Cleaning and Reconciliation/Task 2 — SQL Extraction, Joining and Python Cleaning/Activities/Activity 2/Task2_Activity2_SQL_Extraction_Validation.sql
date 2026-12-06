-- Task Two SQL extraction and validation scripts
-- Engine: SQLite-compatible SQL; all source tables loaded from supplied CSVs.
-- No arbitrary filters and no unsupported customer-master joins.

-- Q01_CUSTOMER_EXTRACT
SELECT customer_id, snapshot_date, segment, region_code, channel_preference, registration_date, last_activity_date, tenure_days, lifetime_value_band, active_flag, email_valid_flag, phone_valid_flag, completeness_pct, duplicate_suspect, data_quality_score, source_system, open_cases_count, risk_score, preferred_product_cat, notes_code, analyst_role, validation_status FROM customer_master;

-- Q02_SALES_EXTRACT
SELECT transaction_id, transaction_date, customer_id, product_category, channel, region_code, quantity, unit_price, discount_pct, net_revenue, cost_amount, margin_pct, payment_status, promo_flag, return_flag, data_clean_flag, outlier_flag, source_file_ref, analyst_role, validation_pass, notes_code, active_flag FROM sales_transactions;

-- Q03_BEHAVIOUR_EXTRACT
SELECT event_id, event_date, customer_id, event_type, channel, session_length_sec, pages_viewed, conversion_flag, device_type, campaign_code, product_category, engagement_score, bounce_flag, region_code, data_quality_flag, source_system, analyst_role, notes_code, anomaly_flag, validated_flag, segment_at_event, active_flag FROM behaviour_events;

-- Q04_CUSTOMER_KEY_CHECK
SELECT COUNT(*) AS rows_total, COUNT(DISTINCT customer_id) AS distinct_customer_ids, SUM(CASE WHEN customer_id IS NULL OR TRIM(customer_id)='' THEN 1 ELSE 0 END) AS missing_customer_ids FROM customer_master;

-- Q05_SALES_KEY_CHECK
SELECT COUNT(*) AS rows_total, COUNT(DISTINCT transaction_id) AS distinct_transaction_ids, SUM(CASE WHEN transaction_id IS NULL OR TRIM(transaction_id)='' THEN 1 ELSE 0 END) AS missing_transaction_ids FROM sales_transactions;

-- Q06_EVENT_KEY_CHECK
SELECT COUNT(*) AS rows_total, COUNT(DISTINCT event_id) AS distinct_event_ids, SUM(CASE WHEN event_id IS NULL OR TRIM(event_id)='' THEN 1 ELSE 0 END) AS missing_event_ids FROM behaviour_events;

-- Q07_CUSTOMER_ID_OVERLAP
SELECT COUNT(DISTINCT s.customer_id) AS sales_event_customer_id_overlap FROM sales_transactions s INNER JOIN behaviour_events e ON s.customer_id=e.customer_id;
