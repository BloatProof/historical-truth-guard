-- models/sandbox_full.sql

SELECT
  DATE(event_time) AS date,
  SUM(amount) AS total_revenue
FROM order_events
GROUP BY 1;
