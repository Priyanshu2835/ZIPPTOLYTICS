
-- =========================================================
-- ZIPPTOLYTICS: NIGHT PROFITABILITY ANALYSIS
-- File: 03_profitability.sql
-- Launch date: 28 September 2026
-- Analysis period: 56 calendar nights
-- =========================================================


-- COST ASSUMPTIONS
-- Gross margin on goods: 22%
-- Packaging cost: Rs. 7 per order
-- Night store cost: Rs. 2,300 per enabled store per night
-- Rider cost: varies by order hour
--
-- Net goods value = GMV - discount - refunded GMV
-- Net revenue = 22% of net goods value + delivery fee


-- DIAGNOSTIC:
-- Verify night-enabled stores and their city distribution.

SELECT
    city,
    COUNT(*) AS total_stores,
    SUM(CASE WHEN night_enabled = 1 THEN 1 ELSE 0 END)
        AS night_enabled_stores
FROM stores
GROUP BY city
ORDER BY city;


-- QUESTION 6:
-- What is contribution margin per order for night and day?
--
-- Night fixed costs include every enabled store-night,
-- even when that store received zero night orders.
--
-- The analysis window is 28 Sep through 22 Nov 2026,
-- inclusive: 56 calendar nights.


WITH order_costs AS (
    SELECT
        o.order_id,
        o.city,
        o.is_night,

        (
            0.22 * (
                o.gmv - o.discount - o.refund_gmv
            )
            + o.delivery_fee
            - c.rider_cost_per_order
            - 7.0
        ) AS variable_contribution

    FROM clean_orders o
    JOIN cost_rider_by_hour c
        ON o.hour_ist = c.hour

    WHERE date(o.created_ist) >= '2026-09-28'
),

night_store_cost AS (
    SELECT
        COUNT(*) * 56 * 2300.0 AS total_fixed_night_cost
    FROM stores
    WHERE night_enabled = 1
),

period_totals AS (
    SELECT
        is_night,
        COUNT(*) AS total_orders,
        SUM(variable_contribution) AS total_variable_contribution
    FROM order_costs
    GROUP BY is_night
)

SELECT
    CASE
        WHEN p.is_night = 1 THEN 'Night'
        ELSE 'Day'
    END AS order_period,

    p.total_orders,

    ROUND(p.total_variable_contribution, 2)
        AS variable_contribution,

    ROUND(
        CASE
            WHEN p.is_night = 1
                THEN s.total_fixed_night_cost
            ELSE 0
        END,
        2
    ) AS fixed_night_store_cost,

    ROUND(
        (
            p.total_variable_contribution
            -
            CASE
                WHEN p.is_night = 1
                    THEN s.total_fixed_night_cost
                ELSE 0
            END
        ) / p.total_orders,
        2
    ) AS contribution_margin_per_order

FROM period_totals p
CROSS JOIN night_store_cost s
ORDER BY p.is_night DESC;


-- QUESTION 7:
-- Which city has the most negative contribution margin
-- per night order?
--
-- Each city bears the cost of all its enabled stores
-- for all 56 nights, including zero-order store-nights.


WITH night_orders AS (
    SELECT
        o.order_id,
        o.city,

        (
            0.22 * (
                o.gmv - o.discount - o.refund_gmv
            )
            + o.delivery_fee
            - c.rider_cost_per_order
            - 7.0
        ) AS variable_contribution

    FROM clean_orders o
    JOIN cost_rider_by_hour c
        ON o.hour_ist = c.hour

    WHERE date(o.created_ist) >= '2026-09-28'
      AND o.is_night = 1
),

city_order_totals AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(variable_contribution)
            AS variable_contribution
    FROM night_orders
    GROUP BY city
),

city_store_costs AS (
    SELECT
        city,
        COUNT(*) AS night_enabled_stores,
        COUNT(*) * 56 * 2300.0 AS fixed_night_cost
    FROM stores
    WHERE night_enabled = 1
    GROUP BY city
)

SELECT
    o.city,
    o.night_orders,
    COALESCE(s.night_enabled_stores, 0)
        AS night_enabled_stores,

    ROUND(o.variable_contribution, 2)
        AS variable_contribution,

    ROUND(COALESCE(s.fixed_night_cost, 0), 2)
        AS fixed_night_cost,

    ROUND(
        (
            o.variable_contribution
            - COALESCE(s.fixed_night_cost, 0)
        ) / o.night_orders,
        2
    ) AS contribution_margin_per_night_order

FROM city_order_totals o
LEFT JOIN city_store_costs s
    ON o.city = s.city

ORDER BY contribution_margin_per_night_order ASC;
