-- one row per branch and month. A month without loans gets a 0, otherwise the chart would have a gap. For Q1 and the months in Q2
WITH months AS (
    SELECT DISTINCT date_trunc('month', loan_date) AS month FROM silver.loans
),
monthly AS (
    SELECT
        branch_id,
        date_trunc('month', loan_date) AS month,
        COUNT(*) AS loans,
        SUM(CASE WHEN return_date_valid THEN 1 ELSE 0 END) AS valid_returns,
        SUM(CASE WHEN loan_status = 'Returned late' THEN 1 ELSE 0 END) AS late_returns,
        SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS not_returned,
        SUM(CASE WHEN loan_status = 'Presumed lost' THEN 1 ELSE 0 END) AS presumed_lost,
        SUM(COALESCE(fine_gbp, 0)) AS fines_gbp,
        SUM(CASE WHEN fine_gbp > 0 THEN 1 ELSE 0 END) AS loans_fined
    FROM silver.loans
    GROUP BY ALL
)
SELECT
    b.branch_id,
    b.branch_name,
    b.area,
    CAST(months.month AS DATE) AS month,
    COALESCE(m.loans, 0) AS loans,
    COALESCE(m.valid_returns, 0) AS valid_returns,
    COALESCE(m.late_returns, 0) AS late_returns,
    COALESCE(m.not_returned, 0) AS not_returned,
    COALESCE(m.presumed_lost, 0) AS presumed_lost,
    CAST(COALESCE(m.fines_gbp, 0) AS DECIMAL(10, 2)) AS fines_gbp,
    COALESCE(m.loans_fined, 0) AS loans_fined
FROM silver.branches AS b
CROSS JOIN months
LEFT JOIN monthly AS m ON m.branch_id = b.branch_id AND m.month = months.month
ORDER BY b.branch_id, month
