-- IST conversion: legacy_pos is stamped in UTC (suffix Z), app is already IST
CREATE OR REPLACE TABLE typed AS
SELECT order_id, regexp_replace(order_id,'-R$','') AS base_id, customer_id, store_id, rider_id, status,
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP)
    + CASE WHEN source_system='legacy_pos' THEN INTERVAL '330 minutes' ELSE INTERVAL '0 minutes' END AS ts,
  gmv, discount, delivery_fee, promo_code, promised_minutes, delivered_minutes, is_test
FROM raw;
-- one row per (order_id, status); then drop test orders
CREATE OR REPLACE TABLE dedup AS SELECT * FROM typed
  QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY ts)=1;
CREATE OR REPLACE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;
CREATE OR REPLACE TABLE refunds AS SELECT base_id, -sum(gmv) AS refunded FROM clean WHERE status='REFUNDED' GROUP BY 1;
CREATE OR REPLACE TABLE orders_f AS
SELECT c.*, coalesce(r.refunded,0) AS refunded, hour(ts) AS hr,
  CASE WHEN hour(ts)<4 THEN 'night' ELSE 'day' END AS period,
  ts >= TIMESTAMP '2026-09-28' AS post, h.rider_cost_per_order AS rider_cost,
  0.22*(gmv-discount)+delivery_fee AS net_revenue
FROM clean c LEFT JOIN refunds r ON c.order_id=r.base_id
JOIN rider h ON h.hour=hour(c.ts) WHERE status='DELIVERED';
-- every night-enabled store is charged for every night since launch
CREATE OR REPLACE TABLE night_cost AS
SELECT city, count(*) * (SELECT date_diff('day', DATE '2026-09-28', max(ts)::DATE)+1 FROM orders_f) * 2300.0 AS cost
FROM stores WHERE night_enabled GROUP BY city;
