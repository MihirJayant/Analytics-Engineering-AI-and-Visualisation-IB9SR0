-- one row per item, also the ones nobody borrowed, because Q4 asks for them. For Q3 and Q4
WITH per_item AS (
    SELECT
        item_id,
        COUNT(*) AS loans,
        CAST(SUM(CASE WHEN return_date_valid THEN 1 ELSE 0 END) AS INTEGER) AS valid_returns,
        CAST(SUM(CASE WHEN loan_status = 'Returned late' THEN 1 ELSE 0 END) AS INTEGER) AS late_returns,
        CAST(SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS INTEGER) AS not_returned,
        CAST(SUM(CASE WHEN item_already_out THEN 1 ELSE 0 END) AS INTEGER) AS loans_while_already_out,
        CAST(MAX(loan_date) AS DATE) AS last_loan_date
    FROM silver.loans
    GROUP BY item_id
)
SELECT
    i.item_id,
    i.title,
    i.item_type,
    i.category,
    i.home_branch_id,
    b.branch_name AS home_branch_name,
    CAST(i.replacement_cost_gbp AS DECIMAL(10, 2)) AS replacement_cost_gbp,
    COALESCE(p.loans, 0) AS loans,
    CASE WHEN p.loans IS NULL THEN 1 ELSE 0 END AS is_never_borrowed,
    COALESCE(p.valid_returns, 0) AS valid_returns,
    COALESCE(p.late_returns, 0) AS late_returns,
    COALESCE(p.not_returned, 0) AS not_returned,
    COALESCE(p.loans_while_already_out, 0) AS loans_while_already_out,
    p.last_loan_date
FROM silver.items AS i
LEFT JOIN silver.branches AS b ON b.branch_id = i.home_branch_id
-- LEFT JOIN, so an item without a loan stays in the table
LEFT JOIN per_item AS p ON p.item_id = i.item_id
ORDER BY i.item_id
