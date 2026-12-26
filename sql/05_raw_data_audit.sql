
-- =========================================================
-- ZIPPTOLYTICS: RAW DATA AUDIT
-- Questions 10 and 11
-- =========================================================


-- QUESTION 10:
-- How many duplicate order rows were removed?
--
-- One duplicate row is counted for each occurrence
-- beyond the first row for the same order_id.

WITH duplicate_groups AS (
    SELECT
        order_id,
        COUNT(*) AS occurrences
    FROM raw_orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
)

SELECT
    SUM(occurrences - 1) AS duplicate_rows_removed,
    COUNT(*) AS duplicated_order_ids
FROM duplicate_groups;


-- QUESTION 11:
-- How many raw rows have timestamps stamped in UTC?
--
-- UTC source timestamps end with Z.
-- These are identified before IST conversion.

SELECT
    COUNT(*) AS utc_timestamp_rows
FROM raw_orders
WHERE TRIM(created_at) LIKE '%Z';


-- Additional audit: raw source-system distribution.

SELECT
    source_system,
    COUNT(*) AS total_rows,
    SUM(
        CASE
            WHEN TRIM(created_at) LIKE '%Z' THEN 1
            ELSE 0
        END
    ) AS utc_timestamp_rows
FROM raw_orders
GROUP BY source_system;
