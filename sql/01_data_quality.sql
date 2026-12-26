
-- =========================================================
-- ZIPPTOLYTICS: DATA QUALITY AND CLEANING ANALYSIS
-- File: 01_data_quality.sql
-- =========================================================


-- QUESTION 1:
-- How many delivered orders remain after cleaning?

SELECT
    COUNT(*) AS cleaned_delivered_orders
FROM clean_orders;


-- DATA QUALITY CHECK 1:
-- Verify that every record is a delivered order.

SELECT
    status,
    COUNT(*) AS total_orders
FROM clean_orders
GROUP BY status;


-- DATA QUALITY CHECK 2:
-- Verify that no duplicate order IDs remain.

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows
FROM clean_orders;


-- DATA QUALITY CHECK 3:
-- Check the distribution of night and day orders.

SELECT
    CASE
        WHEN is_night = 1 THEN 'Night'
        ELSE 'Day'
    END AS order_period,
    COUNT(*) AS total_orders
FROM clean_orders
GROUP BY is_night;
