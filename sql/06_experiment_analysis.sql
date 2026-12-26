
-- =========================================================
-- ZIPPTOLYTICS: RANDOMIZED EXPERIMENT ANALYSIS
-- Question 12
-- Launch date: 28 September 2026
-- =========================================================


-- STEP 1: Verify randomized assignment sizes.

SELECT
    experiment_group,
    COUNT(*) AS assigned_users
FROM experiment_assignment
GROUP BY experiment_group
ORDER BY experiment_group;


-- STEP 2: Calculate night orders per assigned user.

WITH group_users AS (
    SELECT
        experiment_group,
        COUNT(DISTINCT customer_id) AS assigned_users
    FROM experiment_assignment
    GROUP BY experiment_group
),

night_orders AS (
    SELECT
        a.experiment_group,
        COUNT(o.order_id) AS total_night_orders
    FROM experiment_assignment a

    LEFT JOIN clean_orders o
        ON a.customer_id = o.customer_id
       AND date(o.created_ist) >= '2026-09-28'
       AND o.is_night = 1

    GROUP BY a.experiment_group
),

experiment_metrics AS (
    SELECT
        u.experiment_group,
        u.assigned_users,
        n.total_night_orders,

        1.0 * n.total_night_orders
            / u.assigned_users AS night_orders_per_user

    FROM group_users u
    JOIN night_orders n
        ON u.experiment_group = n.experiment_group
)

SELECT
    experiment_group,
    assigned_users,
    total_night_orders,

    ROUND(night_orders_per_user, 4)
        AS night_orders_per_assigned_user

FROM experiment_metrics
ORDER BY experiment_group;


-- STEP 3: Calculate percentage lift of free delivery
-- relative to the control group.

WITH group_users AS (
    SELECT
        experiment_group,
        COUNT(DISTINCT customer_id) AS assigned_users
    FROM experiment_assignment
    GROUP BY experiment_group
),

night_orders AS (
    SELECT
        a.experiment_group,
        COUNT(o.order_id) AS total_night_orders
    FROM experiment_assignment a

    LEFT JOIN clean_orders o
        ON a.customer_id = o.customer_id
       AND date(o.created_ist) >= '2026-09-28'
       AND o.is_night = 1

    GROUP BY a.experiment_group
),

rates AS (
    SELECT
        u.experiment_group,
        1.0 * n.total_night_orders
            / u.assigned_users AS orders_per_user

    FROM group_users u
    JOIN night_orders n
        ON u.experiment_group = n.experiment_group
)

SELECT
    ROUND(
        100.0 * (
            MAX(
                CASE
                    WHEN experiment_group = 'free_delivery'
                    THEN orders_per_user
                END
            )
            /
            NULLIF(
                MAX(
                    CASE
                        WHEN experiment_group = 'control'
                        THEN orders_per_user
                    END
                ),
                0
            ) - 1
        ),
        2
    ) AS free_delivery_lift_pct

FROM rates;
