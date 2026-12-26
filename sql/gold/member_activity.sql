-- one row per member. No postcode and no join date, my questions don't need them. For Q9, Q10 and Q11
WITH per_member AS (
    SELECT
        l.member_id,
        COUNT(*) AS loans,
        CAST(SUM(CASE WHEN l.return_date_valid THEN 1 ELSE 0 END) AS INTEGER) AS valid_returns,
        CAST(SUM(CASE WHEN l.loan_status = 'Returned late' THEN 1 ELSE 0 END) AS INTEGER) AS late_returns,
        SUM(COALESCE(l.fine_gbp, 0)) AS fines_gbp,
        COUNT(DISTINCT l.branch_id) AS branches_used,
        CAST(SUM(CASE WHEN l.branch_id = m.home_branch_id THEN 1 ELSE 0 END) AS INTEGER) AS loans_at_home_branch
    FROM silver.loans AS l
    JOIN silver.members AS m ON m.member_id = l.member_id
    GROUP BY l.member_id
)
SELECT
    m.member_id,
    m.age_band,
    m.age_band_order,
    m.membership_type,
    m.home_branch_id,
    b.branch_name AS home_branch_name,
    COALESCE(p.loans, 0) AS loans,
    CASE WHEN p.loans IS NULL THEN 0 ELSE 1 END AS is_active,
    CASE WHEN p.loans IS NULL THEN '0'
         WHEN p.loans <= 2 THEN '1-2'
         WHEN p.loans <= 5 THEN '3-5'
         WHEN p.loans <= 10 THEN '6-10'
         WHEN p.loans <= 20 THEN '11-20'
         ELSE '21+' END AS loans_band,
    CASE WHEN p.loans IS NULL THEN 0
         WHEN p.loans <= 2 THEN 1
         WHEN p.loans <= 5 THEN 2
         WHEN p.loans <= 10 THEN 3
         WHEN p.loans <= 20 THEN 4
         ELSE 5 END AS loans_band_order,
    COALESCE(p.valid_returns, 0) AS valid_returns,
    COALESCE(p.late_returns, 0) AS late_returns,
    CAST(COALESCE(p.fines_gbp, 0) AS DECIMAL(10, 2)) AS fines_gbp,
    COALESCE(p.branches_used, 0) AS branches_used,
    COALESCE(p.loans_at_home_branch, 0) AS loans_at_home_branch,
    COALESCE(p.loans, 0) - COALESCE(p.loans_at_home_branch, 0) AS loans_at_other_branches
FROM silver.members AS m
LEFT JOIN silver.branches AS b ON b.branch_id = m.home_branch_id
-- LEFT JOIN, so a member without a loan stays in the table
LEFT JOIN per_member AS p ON p.member_id = m.member_id
ORDER BY m.member_id
