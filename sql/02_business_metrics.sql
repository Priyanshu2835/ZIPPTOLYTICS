
-- =========================================================
-- ZIPPTOLYTICS: BUSINESS METRICS
-- File: 02_business_metrics.sql
-- Launch date: 28 September 2026
-- =========================================================


-- QUESTION 2:
-- What is net GMV by city since launch, ranked highest first?
-- Net GMV = GMV - refunded GMV

SELECT
    city,
    ROUND(SUM(gmv - refund_gmv), 2) AS net_gmv
FROM clean_orders
WHERE date(created_ist) >= '2026-09-28'
GROUP BY city
ORDER BY net_gmv DESC;


-- QUESTION 3:
-- What percentage of delivered orders since launch
-- were placed during night hours (00:00-04:00)?

SELECT
    COUNT(*) AS total_orders,
    SUM(is_night) AS night_orders,
    ROUND(
        100.0 * SUM(is_night) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM clean_orders
WHERE date(created_ist) >= '2026-09-28';


-- QUESTION 4:
-- What is the average order value (GMV)
-- for night and day orders since launch?

SELECT
    CASE
        WHEN is_night = 1 THEN 'Night'
        ELSE 'Day'
    END AS order_period,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM clean_orders
WHERE date(created_ist) >= '2026-09-28'
GROUP BY is_night
ORDER BY is_night DESC;


-- QUESTION 5:
-- What percentage of orders were delivered on time
-- during night and day since launch?
-- On time = delivered_minutes <= promised_minutes

SELECT
    CASE
        WHEN is_night = 1 THEN 'Night'
        ELSE 'Day'
    END AS order_period,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes THEN 1
            ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage
FROM clean_orders
WHERE date(created_ist) >= '2026-09-28'
GROUP BY is_night
ORDER BY is_night DESC;
