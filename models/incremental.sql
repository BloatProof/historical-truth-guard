-- models/incremental.sql

SELECT
  DATE(event_time) AS date,
  SUM(amount) AS total_revenue
FROM order_events
WHERE event_time >= (
    SELECT MAX(date)
    FROM daily_revenue
)
GROUP BY 1;
