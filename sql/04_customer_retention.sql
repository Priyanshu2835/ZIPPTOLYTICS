
-- =========================================================
-- ZIPPTOLYTICS: CUSTOMER RETENTION AND REFUNDS
-- File: 04_customer_retention.sql
-- Launch date: 28 September 2026
-- =========================================================


-- QUESTION 8:
-- Among customers with at least one night order,
-- what percentage placed 2 or more night orders?

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM clean_orders
    WHERE date(created_ist) >= '2026-09-28'
      AND is_night = 1
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS customers_with_night_orders,

    SUM(
        CASE
            WHEN night_order_count >= 2 THEN 1
            ELSE 0
        END
    ) AS repeat_night_customers,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN night_order_count >= 2 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_pct

FROM customer_night_orders;


-- QUESTION 9:
-- What percentage of GMV was refunded for night vs day?
--
-- Refunds are linked to the original delivered order.
-- Refund GMV is stored as a positive amount in refund_gmv.

SELECT
    CASE
        WHEN is_night = 1 THEN 'Night'
        ELSE 'Day'
    END AS order_period,

    COUNT(*) AS delivered_orders,

    ROUND(SUM(gmv), 2) AS total_gmv,

    ROUND(SUM(refund_gmv), 2) AS refunded_gmv,

    ROUND(
        100.0 * SUM(refund_gmv) / NULLIF(SUM(gmv), 0),
        2
    ) AS refund_rate_pct

FROM clean_orders

WHERE date(created_ist) >= '2026-09-28'

GROUP BY is_night
ORDER BY is_night DESC;
